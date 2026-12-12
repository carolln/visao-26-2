# Vehicle count

Count the unique objects that pass an imaginary line in a video or a webcam.

YOLO finds the objects and ByteTrack gives each one an id. The program counts
an id one time, when the bottom-center point of its box crosses the line.

## Install

```bash
uv sync
```

## Run

```bash
uv run count-cars                  # the sample video
uv run count-cars my_video.mp4     # a video of your choice
uv run count-cars --webcam         # the camera
uv run count-cars my_video.mp4 --no-window   # count only, no window
```

Press `q` in the window to stop. The program prints the total at the end.

With `--no-window` there is no video window and no drawing. The program only
reads the video and prints the total. Use Ctrl+C to stop it early.

## The line

The line is in `src/vehicle_count/count_cars.py`:

```python
LINE_START = (0.5, 0.0)  # x, y as a fraction of the frame (0 to 1)
LINE_END = (0.5, 1.0)
```

`(0.5, 0.0)` to `(0.5, 1.0)` is a vertical line in the middle of the frame.
Change the two values to move the line.

## Video source

See `video/video_link.txt` for the download link of the sample video.
