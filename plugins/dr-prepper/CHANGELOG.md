<!-- markdownlint-disable MD024 -->

# Changelog

All notable changes to the `dr-prepper` plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [0.1.1] - 2026-12-01

### Added

- `add-recipe` converts US recipes to metric: oz and cups to g/ml, °F to
  °C with a fan figure, and US ingredient names to UK supermarket ones.

## [0.1.0] - 2026-11-30

### Added

- `add-recipe` skill: turn YouTube recipe videos into Dr. Prepper recipe
  YAMLs with a cropped dish photo and video link, then commit and push.
- `fetch_youtube.py`: fetch a video's title, channel, description and
  candidate frames without yt-dlp.
