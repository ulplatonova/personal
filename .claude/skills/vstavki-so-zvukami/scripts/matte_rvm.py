# Альфа-маска Ульяны (Robust Video Matting) для отрезков «видео продукта на фоне»
# usage: /root/dmx/bin/python matte.py START END OUT.mkv  (время исходника, 60 к/с)
import sys, subprocess, numpy as np, torch
sys.path.insert(0, '/root/rvm')
from model import MattingNetwork
torch.set_num_threads(max(1, __import__('os').cpu_count()))
S, E, OUT = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
W, H = 1080, 1920
net = MattingNetwork('resnet50').eval(); net.load_state_dict(torch.load('/root/rvm/rvm_resnet50.pth', map_location='cpu'))
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(S), '-i', 'source.mov', '-t', str(E - S), '-vf', f'scale={W}:{H}', '-r', '60',
                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '60', '-i', '-',
                        '-c:v', 'ffv1', OUT], stdin=subprocess.PIPE)
rec = [None] * 4; n = 0; first = True
with torch.no_grad():
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        x = torch.from_numpy(np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()).permute(2, 0, 1)[None].float() / 255
        if first:  # прогрев рекуррентного состояния на первом кадре
            for _ in range(8): _, _, *rec = net(x, *rec, downsample_ratio=0.25)
            first = False
        fgr, pha, *rec = net(x, *rec, downsample_ratio=0.25)
        enc.stdin.write((pha[0, 0].clamp(0, 1).numpy() * 255).round().astype(np.uint8).tobytes()); n += 1
        if n % 60 == 0: print(n, flush=True)
enc.stdin.close(); enc.wait(); print('frames', n)
