from selection.photo_ranker import PhotoRanker

class PhotoSelector:

    def __init__(self):
        self.ranker = PhotoRanker()

    def select_best(self, analyzed_images, count=6):

        valid_images = []

        for img in analyzed_images:

            if img["blur"] < 30:
                continue

            img["score"] = self.ranker.score(img)

            valid_images.append(img)

        valid_images.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return valid_images[:count]