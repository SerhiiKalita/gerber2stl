# Gerber → STL (Goo) Converter

A Python tool that converts Gerber PCB files into a 3D exposure mask format (Goo).

It is designed for generating UV exposure layers used in photopolymer PCB processing (not for 3D printing).

## Purpose

This tool generates 3D-based exposure masks for resin/photopolymer workflows, where the output is used to expose photoresist using MSLA-style UV printers.

## Features

- Converts Gerber files into 3D exposure geometry (Goo format)
- Supports configurable scaling and PCB proportions
- Generates per-layer exposure data
- Works with MSLA UV exposure printers
- Includes example configuration for **Elegoo Saturn 3 Ultra** (`target/` directory)

## Important

This tool is **not intended for 3D printing of physical models**.  
It is used for **UV exposure of photoresist in PCB manufacturing workflows**.

---

## CLI Usage

```bash
python main.py \
  --input-dir gerber \
  --output-dir out \
  --target target/Elegoo Saturn 3 Ultra.json \
  --name Main.GTL \
  --exposure 12 \
  --mirror \
  --no-reversed