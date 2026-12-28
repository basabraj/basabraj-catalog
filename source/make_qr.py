# (i) install and check libraries
import subprocess
import sys
from importlib import metadata


class EnvironmentChecker:
    def __init__(self, packages):
        self.packages = tuple(packages)

    def installed_version(self, name):
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            return None

    def ensure(self):
        for name in self.packages:
            if self.installed_version(name) is None:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", name])

    def report(self):
        print(f"python: {sys.version.split()[0]}")
        for name in self.packages:
            print(f"{name}: {self.installed_version(name)}")

    def run(self):
        self.ensure()
        self.report()


EnvironmentChecker(("segno", "opencv-python-headless")).run()

# (ii) importing libraries
import argparse
from dataclasses import dataclass
from pathlib import Path

import cv2
import segno


# (iii) input
@dataclass(frozen=True)
class QrConfig:
    url: str
    out_dir: Path
    stem: str = "basabraj_card_qr"
    error_level: str = "h"
    border: int = 4
    png_scale: int = 20
    svg_scale: int = 10
    dark: str = "#000000"
    light: str = "#ffffff"
    check_sizes: tuple = (0, 600, 400, 250, 150)

    @property
    def png_path(self):
        return self.out_dir / f"{self.stem}.png"

    @property
    def svg_path(self):
        return self.out_dir / f"{self.stem}.svg"

    @classmethod
    def from_args(cls):
        parser = argparse.ArgumentParser()
        parser.add_argument("url")
        parser.add_argument("--out", required=True)
        args = parser.parse_args()
        return cls(url=args.url, out_dir=Path(args.out))


# (iv) body
class QrGenerator:
    def __init__(self, config):
        self.config = config
        self.code = None

    def build(self):
        self.code = segno.make(
            self.config.url,
            error=self.config.error_level,
            micro=False,
            boost_error=False,
        )
        return self.code

    def save(self):
        cfg = self.config
        cfg.out_dir.mkdir(parents=True, exist_ok=True)
        self.code.save(
            str(cfg.png_path),
            scale=cfg.png_scale,
            border=cfg.border,
            dark=cfg.dark,
            light=cfg.light,
        )
        self.code.save(
            str(cfg.svg_path),
            scale=cfg.svg_scale,
            border=cfg.border,
            dark=cfg.dark,
            light=cfg.light,
        )

    def describe(self):
        rows, cols = self.code.symbol_size(border=0)
        return {
            "version": self.code.version,
            "error_level": self.code.error,
            "modules": f"{rows}x{cols}",
            "png": str(self.config.png_path),
            "svg": str(self.config.svg_path),
        }


class QrVerifier:
    def __init__(self, config):
        self.config = config
        self.detector = cv2.QRCodeDetector()

    def load(self):
        image = cv2.imread(str(self.config.png_path))
        if image is None:
            raise FileNotFoundError(self.config.png_path)
        return image

    def resized(self, image, side):
        if side == 0:
            return image
        return cv2.resize(image, (side, side), interpolation=cv2.INTER_AREA)

    def decode(self, image):
        text, _, _ = self.detector.detectAndDecode(image)
        return text

    def run(self):
        base = self.load()
        results = []
        for side in self.config.check_sizes:
            image = self.resized(base, side)
            decoded = self.decode(image)
            shown = side if side else base.shape[0]
            results.append((shown, decoded == self.config.url, decoded))
        return results


class Pipeline:
    def __init__(self, config):
        self.config = config

    def run(self):
        generator = QrGenerator(self.config)
        generator.build()
        generator.save()
        for key, value in generator.describe().items():
            print(f"{key}: {value}")
        results = QrVerifier(self.config).run()
        for side, ok, decoded in results:
            print(f"{side}px: {'OK' if ok else 'FAIL'} -> {decoded!r}")
        return all(ok for _, ok, _ in results)


if __name__ == "__main__":
    success = Pipeline(QrConfig.from_args()).run()
    sys.exit(0 if success else 1)
