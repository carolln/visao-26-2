from ultralytics import YOLO
import cv2

def main():

    model = YOLO("yolo26n.pt")  #
    results = model(source="./video/car_video.mp4", device="cpu", stream=True, verbose=False)  #

    for r in results:
        cv2.imshow("YOLO Video", r.plot())
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()