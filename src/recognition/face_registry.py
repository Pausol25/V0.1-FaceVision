"""Local, consent-based face registration and matching."""

from __future__ import annotations

import json
import re
import shutil
import unicodedata
from datetime import UTC, datetime
from pathlib import Path

import cv2
import numpy as np


class FaceRegistry:
    """Stores enrolled face samples locally and identifies similar samples."""

    def __init__(self, storage_path: str | Path, match_threshold: float = 0.82):
        self.storage_path = Path(storage_path)
        self.metadata_path = self.storage_path / "people.json"
        self.match_threshold = match_threshold
        self.people = self._load_people()
        self.samples = self._load_samples()

    def register(self, name: str, face_image: np.ndarray) -> Path:
        """Save an enrolled face image locally and make it immediately searchable."""
        display_name = name.strip()
        if not display_name:
            raise ValueError("A name is required to register a person.")

        person_id = self._person_id(display_name)
        person_directory = self.storage_path / person_id
        person_directory.mkdir(parents=True, exist_ok=True)
        self.people[person_id] = display_name
        self._save_people()

        filename = datetime.now(UTC).strftime("%Y%m%d-%H%M%S-%f") + ".png"
        image_path = person_directory / filename
        if not cv2.imwrite(str(image_path), face_image):
            raise OSError(f"Could not save face sample to {image_path}")

        self.samples.append((display_name, self._embedding(face_image)))
        return image_path

    def identify(self, face_image: np.ndarray) -> str | None:
        """Return the closest enrolled name, or None if it is not similar enough."""
        if not self.samples:
            return None

        embedding = self._embedding(face_image)
        name, score = max(
            ((name, float(np.dot(embedding, sample))) for name, sample in self.samples),
            key=lambda result: result[1],
        )
        return name if score >= self.match_threshold else None

    def list_people(self) -> list[tuple[str, str, int]]:
        """Return each registered person and their number of saved samples."""
        return [
            (
                person_id,
                name,
                len(list((self.storage_path / person_id).glob("*.png"))),
            )
            for person_id, name in sorted(
                self.people.items(), key=lambda person: person[1].lower()
            )
        ]

    def delete_person(self, person_id: str) -> None:
        """Permanently remove a person's locally stored face samples."""
        if person_id not in self.people:
            raise KeyError(f"No registered person with id {person_id!r}.")

        person_directory = self.storage_path / person_id
        if person_directory.exists():
            shutil.rmtree(person_directory)
        del self.people[person_id]
        self._save_people()
        self.samples = self._load_samples()

    def _load_people(self) -> dict[str, str]:
        if not self.metadata_path.exists():
            return {}
        return json.loads(self.metadata_path.read_text(encoding="utf-8"))

    def _save_people(self) -> None:
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.metadata_path.write_text(
            json.dumps(self.people, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _load_samples(self) -> list[tuple[str, np.ndarray]]:
        samples = []
        for person_id, name in self.people.items():
            for image_path in (self.storage_path / person_id).glob("*.png"):
                image = cv2.imread(str(image_path))
                if image is not None:
                    samples.append((name, self._embedding(image)))
        return samples

    @staticmethod
    def _person_id(name: str) -> str:
        normalized = unicodedata.normalize("NFKD", name).encode("ascii", "ignore")
        safe_name = re.sub(r"[^a-z0-9]+", "-", normalized.decode().lower()).strip("-")
        if not safe_name:
            raise ValueError("The name must contain letters or numbers.")
        return safe_name

    @staticmethod
    def _embedding(face_image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA)
        normalized = cv2.equalizeHist(resized).astype(np.float32).flatten()
        normalized -= normalized.mean()
        return normalized / (np.linalg.norm(normalized) + 1e-8)
