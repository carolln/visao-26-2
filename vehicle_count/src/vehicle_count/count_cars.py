"""
usage:
    count-cars                    # default video
    count-cars other_video.mp4    # your video
    count-cars --webcam           # camera
    count-cars my_video.mp4 --no-window   # count only, no window

"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
from ultralytics import YOLO

MODEL = "yolo26n.pt"
VIDEO = "video/car_video.mp4"

LINE_START = (0.0, 0.2)
LINE_END = (1, 0.8)


def crosses(a: tuple[float, float], b: tuple[float, float],
            c: tuple[float, float], d: tuple[float, float]) -> bool:
    """True when the segment a-b crosses the line c-d."""

    def area(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])

    return area(c, d, a) * area(c, d, b) < 0 and area(a, b, c) * area(a, b, d) < 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Count objects that cross a line.")
    parser.add_argument("video", nargs="?", default=VIDEO,
                        help=f"video file (default: {VIDEO})")
    parser.add_argument("--webcam", action="store_true", help="use the webcam")
    parser.add_argument("--no-window", action="store_true",
                        help="do not show the video, print the count only")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.webcam:
        source, title = 0, "webcam"
    else:
        source = Path(args.video)
        if not source.exists():
            raise SystemExit(f"Video not found: {source}")
        title = str(source)

    model = YOLO(MODEL)
    results = model.track(
        source=source,
        stream=True,
        persist=True,
        tracker="bytetrack.yaml",
        verbose=False,
    )

    show = not args.no_window
    counted: set[int] = set()
    last_point: dict[int, tuple[float, float]] = {}
    line = None

    try:
        for result in results:
            frame = result.orig_img
            height, width = frame.shape[:2]
            if line is None:  # frame size is known only now, mostly for the webcam
                line = (
                    (int(LINE_START[0] * width), int(LINE_START[1] * height)),
                    (int(LINE_END[0] * width), int(LINE_END[1] * height)),
                )

            boxes = result.boxes
            if boxes is not None and boxes.id is not None:
                for track_id, (x1, y1, x2, y2) in zip(boxes.id.int().tolist(), boxes.xyxy.tolist()):
                    point = ((x1 + x2) / 2, y2)  # bottom-center = point on the ground
                    previous = last_point.get(track_id)
                    if previous is not None and track_id not in counted:
                        if crosses(previous, point, *line):
                            counted.add(track_id)
                    last_point[track_id] = point

                    if show:
                        color = (0, 0, 255) if track_id in counted else (0, 220, 0)
                        cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), color, 2)
                        cv2.putText(frame, f"#{track_id}", (int(x1), int(y1) - 5),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2, cv2.LINE_AA)

            if show:
                text = f"Count: {len(counted)}"
                cv2.line(frame, *line, (0, 255, 0), 3)
                cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 6, cv2.LINE_AA)
                cv2.putText(frame, text, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 0), 2, cv2.LINE_AA)
                cv2.imshow(title, frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    except KeyboardInterrupt:
        pass  # Ctrl+C stops the count-only mode

    if show:
        cv2.destroyAllWindows()
    print(f"Total counted: {len(counted)}")


if __name__ == "__main__":
    main()
