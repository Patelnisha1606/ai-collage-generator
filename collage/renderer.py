class Renderer:

    @staticmethod
    def save(
        canvas,
        path
    ):

        canvas.save(
            path,
            quality=95
        )