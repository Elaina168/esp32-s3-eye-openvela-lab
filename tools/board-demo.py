import array
import base64
import fcntl
import glob
import os
import pathlib
import re
import select
import sys
import termios
import time
import tty
import wave

directory = pathlib.Path(__file__).resolve().parent
port, = glob.glob('/dev/serial/by-id/usb-Espressif_USB_JTAG_serial_debug_unit*-if00')
with open(port, 'r+b', buffering=0) as serial:
    fd = serial.fileno()
    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    tty.setraw(fd)
    attrs = termios.tcgetattr(fd)
    attrs[2] = (attrs[2] & ~termios.HUPCL) | termios.CLOCAL
    attrs[4] = attrs[5] = termios.B115200
    termios.tcsetattr(fd, termios.TCSANOW, attrs)
    termios.tcflush(fd, termios.TCIFLUSH)

    def command(line, prompt=b'nsh> ', timeout=15, dump=None):
        print(f'>>> {line}', flush=True)
        for byte in line.encode() + b'\r':
            os.write(fd, bytes([byte]))
            time.sleep(.013)
        until = time.monotonic() + timeout
        buf = bytearray()
        while time.monotonic() < until:
            if select.select([fd], [], [], 0.2)[0]:
                packet = os.read(fd, 32768)
                if not packet:
                    raise ConnectionError('Serial device disconnected')
                buf.extend(packet)
            if re.sub(rb'\x1b\[[0-9;]*[A-Za-z]', b'', buf).endswith(prompt):
                if dump:
                    dump.write_bytes(buf)
                else:
                    print(buf.decode(errors='replace'), flush=True)
                return bytes(buf)
        if dump:
            dump.write_bytes(buf)
        else:
            print(buf.decode(errors='replace'), flush=True)
        raise TimeoutError(line)

    recorder = b'nxrecorder> '
    command('')
    command('ls /dev/audio')
    command('free')
    if b'/mnt/sd0 type vfat' not in command('mount'):
        if b'ram19' not in command('ls /dev'):
            command('mkrd -m 19 -s 512 8192')
        command('mkfatfs /dev/ram19')
        command('mount -t vfat /dev/ram19 /mnt/sd0')
    if sys.argv[1] == 'joint':
        command('camera preview 5 2 &')
    elif sys.argv[1] == 'joint-long':
        command('camera preview 8 2 &')
    command('nxrecorder', recorder)
    command('device /dev/audio/pcm_in0', recorder)
    name = sys.argv[2]
    path = f'/mnt/sd0/{name}.pcm'
    channels = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    bits = int(sys.argv[6]) if len(sys.argv) > 6 else 16
    response = command(f'recordraw {path} {channels} {bits} 44100', recorder)
    if re.search(rb'(?:error|busy|no suitable|not found|unknown)', response, re.I):
        raise RuntimeError('Recording rejected')
    print('RECORDING', flush=True)
    camera_log = bytearray()
    start = time.monotonic()
    deadline = start + float(sys.argv[3])
    while time.monotonic() < deadline:
        if select.select([fd], [], [], .05)[0]:
            packet = os.read(fd, 16384)
            if not packet:
                raise ConnectionError('Serial device disconnected')
            camera_log.extend(packet)
            print(packet.decode(errors='replace'), end='', flush=True)
    print(f'STOP_REQUEST_SEC={time.monotonic() - start:.6f}', flush=True)
    camera_log.extend(command('stop', recorder, 12))
    if not re.search(rb'AB RESULT [^\r\n]+valid=\d+ bad=0', camera_log):
        raise RuntimeError('Camera preview result missing or reported bad frames')
    print(f'Stopped after {time.monotonic()-start:.3f}s since start prompt', flush=True)
    command('quit')
    files = command('ls -l /mnt/sd0')
    size = re.search(rb'(\d+)\s+' + re.escape(name.encode()) + rb'\.pcm', files)
    if not size or not int(size[1]):
        raise RuntimeError('No audio bytes')
    if int(size[1]) < 3422160:
        raise RuntimeError('Recording shorter than expected')
    print(f'PCM_BYTES={int(size[1])}', flush=True)

    clip = f'/mnt/sd0/{name}.out'
    chunk = f'/mnt/sd0/{name}.part'
    check = command(f'camera micclip {path} {clip} 22050 33075', timeout=25)
    if b'MICCLIP samples=33075 rate=11025' not in check:
        raise RuntimeError('Audio extraction failed')
    audio = bytearray()
    for part, offset in enumerate(range(0, 66150, 8192)):
        command(f'dd if={clip} of={chunk} bs=8192 skip={part} count=1')
        result = command(f'base64enc -f {chunk}', timeout=55, dump=directory / 'serial-block.log')
        data = re.sub(rb'\x1b\[[0-9;]*[A-Za-z]', b'', result)
        encoded = data.split(b'\n', 1)[1].rsplit(b'nsh> ', 1)[0]
        block = base64.b64decode(b''.join(encoded.split()), validate=True)
        if len(block) != min(8192, 66150-offset):
            raise RuntimeError(f'Incomplete audio block {part}')
        audio.extend(block)
        print(f'WAV_BYTES={len(audio)}/66150', flush=True)

    samples = array.array('h', audio)
    gain = min(32.0, 22000.0 / max(max(map(abs, samples)), 1))
    output = array.array('h', (round(sample * gain) for sample in samples))
    with wave.open(str(directory / 'recording.wav'), 'wb') as wav:
        wav.setparams((1, 2, 11025, 0, 'NONE', 'not compressed'))
        wav.writeframes(output.tobytes())
    command(f'rm {chunk}')
    command(f'rm {clip}')
    command(f'rm {path}')
