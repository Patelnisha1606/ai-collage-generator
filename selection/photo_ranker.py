class PhotoRanker:

    def score(self, result):

        quality = result.get("quality", 0)

        faces = result.get("face_count", 0)

        smiles = result.get("smiles", 0)

        blur = result.get("blur", 0)

        brightness = result.get("brightness", 128)

        brightness_score = max(
            0,
            1 - abs(brightness - 128) / 128
        )

        score = (
            quality * 40 +
            min(faces, 4) * 10 +
            smiles * 5 +
            min(blur / 10, 20) +
            brightness_score * 15
        )

        return round(score, 2)