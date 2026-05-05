import json
import os
import typer
from src.goo import Goo
from src.layer import *
from vendor.pcb_tools.gerber import load_layer
from vendor.pcb_tools.gerber.render import RenderSettings, theme
from vendor.pcb_tools.gerber.render import GerberCairoContext
from PIL import Image

app = typer.Typer()

class gerberGoo:
    def __init__(self, target, input, out, name, exposure, reversed, mirror) -> None:
        self.input = os.path.abspath(os.path.join(os.path.dirname(__file__), input))
        self.out = os.path.abspath(os.path.join(os.path.dirname(__file__), out))

        self.name, self.file_extension = os.path.splitext(name)
        self.exposure = exposure
        self.reversed = reversed
        self.mirror = mirror



        file = open(target)
        self.params = json.load(file)
        file.close()

        self.run()

    def run(self):
        output_name = self.file_extension.lstrip('.').lower()

        self.createFile(self.name + self.file_extension, output_name, reverse=self.reversed, mirror=self.mirror)

        # self.createFile(self.name + '.GTS', 'gts', exposure=60, reverse=True, mirror=True)
        # self.createFile(self.name + '.GBL', 'gbl', exposure=12, reverse=False, mirror=False)
        # self.createFile(self.name + '.GBS', 'gbs', exposure=60, reverse=True, mirror=False)

    def createFile(self, file, out, reverse, mirror):
        params = self.params
        scale = (params['width'] / params['xSize'], params['height'] / params['ySize'])

        settings = RenderSettings(color=theme.COLORS['white'], mirror=mirror)
        bg_settings = RenderSettings(color=(0, 0, 0))

        out = os.path.join(self.out, out)

        layer = load_layer(os.path.join(self.input, self.name + '.GM'))
        ctx = GerberCairoContext(200)
        ctx.render_layer(layer, settings=settings, bgsettings=bg_settings)

        layer = load_layer(os.path.join(self.input, file))
        ctx.render_layer(layer, settings=settings, bgsettings=bg_settings)
        layer_scale = ctx.origin_size
        result = ctx.dump_str()
        ctx.clear()

        width = round(scale[0] * layer_scale[0])
        height = round(scale[1] * layer_scale[1])
        print(layer_scale)

        Image.MAX_IMAGE_PIXELS = None
        image = Image.open(result) 
        image = image.resize((width, height))
        if reverse:
            image = Image.eval(image, lambda x: 255 - x)
        image.save(out+'.png')

        Goo(image.load(), image.size, out+'.goo', params, self.exposure, 0, 0)

@app.command()
def process(
        target: str = "target/Elegoo Saturn 3 Ultra.json",
        input_dir: str = "gerber",
        output_dir: str = "out",
        name: str = "Main.GTL",
        exposure: int = 12, # seconds
        reversed: bool = False,
        mirror: bool = True,
    ):

    gerberGoo(target, input_dir, output_dir, name, exposure, reversed, mirror)

if __name__ == '__main__':
    app()
