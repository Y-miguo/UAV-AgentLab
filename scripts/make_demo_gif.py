from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
ASSETS.mkdir(exist_ok=True)
frames = []
sources = [
    ('Dashboard Overview', ROOT / 'assets' / 'dashboard.png'),
    ('Experiment Charts', ROOT / 'assets' / 'dashboard_with_charts.png'),
    ('Replanning Trajectory', ROOT / 'results' / 'phase3_hybrid_replan.png'),
    ('Ablation Results', ROOT / 'assets' / 'ablation_success_rate.png'),
]
font = ImageFont.load_default()
for title, path in sources:
    if not path.exists():
        continue
    img = Image.open(path).convert('RGB')
    img.thumbnail((1000, 620))
    canvas = Image.new('RGB', (1040, 720), (245, 248, 252))
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, 1040, 74), fill=(15, 23, 42))
    draw.text((32, 26), f'UAV-AgentLab Pro · {title}', fill='white', font=font)
    x = (1040 - img.width) // 2
    canvas.paste(img, (x, 92))
    draw.text((32, 680), 'LLM UAV Mission Planning · Safety Validation · Simulation · Replanning · Paper Figures', fill=(71, 85, 105), font=font)
    frames.extend([canvas] * 8)
if frames:
    frames[0].save(ASSETS / 'demo.gif', save_all=True, append_images=frames[1:], duration=120, loop=0)
    frames[0].save(ASSETS / 'demo_cover.png')
    print(ASSETS / 'demo.gif')
