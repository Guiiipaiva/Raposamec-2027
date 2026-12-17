from picamera2 import Picamera2


def iniciar_camera():
    camera = Picamera2()

    config = camera.create_video_configuration(
        main={"format": "RGB888", "size": (640, 480)}
    )

    camera.configure(config)
    camera.start()

    return camera


def capturar_frame(camera):
    return camera.capture_array()


def encerrar_camera(camera):
    camera.stop()