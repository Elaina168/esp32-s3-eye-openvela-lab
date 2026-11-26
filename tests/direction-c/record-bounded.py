import base64
import glob
import os
import pathlib
import re
import select
import sys
import termios
import time
import tty

directory = pathlib.Path(__file__).resolve().parent
port, = glob.glob('/dev/serial/by-id/usb-Espressif_USB_JTAG_serial_debug_unit*-if00')
with open(port, 'r+b', buffering=0) as serial:
    fd = serial.fileno()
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
    if sys.argv[1] == 'mount':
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
    (directory / f'{name}.started').touch()
    start = time.monotonic()
    deadline = start + float(sys.argv[3])
    while time.monotonic() < deadline:
        if select.select([fd], [], [], .05)[0]:
            packet = os.read(fd, 16384)
            if not packet:
                raise ConnectionError('Serial device disconnected')
            print(packet.decode(errors='replace'), end='', flush=True)
    print(f'STOP_REQUEST_SEC={time.monotonic() - start:.6f}', flush=True)
    command('stop', recorder, 12)
    print(f'Stopped after {time.monotonic()-start:.3f}s since start prompt', flush=True)
    command('quit')
    files = command('ls -l /mnt/sd0')
    size = re.search(rb'(\d+)\s+' + re.escape(name.encode()) + rb'\.pcm', files)
    if not size or not int(size[1]):
        raise RuntimeError('No audio bytes')
    if len(sys.argv) > 4 and int(sys.argv[4]) >= 0:
        part = int(sys.argv[4])
        command(f'dd if={path} of=/mnt/sd0/ch bs=8192 skip={part} count=1')
        trace = directory / f'{name}-part-base64.log'
        result = command('base64enc -f /mnt/sd0/ch', timeout=42, dump=trace)
        data = re.sub(rb'\x1b\[[0-9;]*[A-Za-z]', b'', result)
        encoded = data.split(b'\n', 1)[1].rsplit(b'nsh> ',1)[0]
        payload = base64.b64decode(b''.join(encoded.split()), validate=True)
        if len(payload) != 8192:
            raise RuntimeError(f'Sample length {len(payload)} != 8192')
        (directory / f'{name}-part.pcm').write_bytes(payload)
        print(f'SAMPLE_BYTES={len(payload)}', flush=True)
        command('rm /mnt/sd0/ch')
    print(f'PCM_BYTES={int(size[1])}', flush=True)
    if len(sys.argv) <= 7 or sys.argv[7] != 'keep':
        command(f'rm {path}')
    command('free')
