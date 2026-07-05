import librosa
import numpy as np


class VoiceAnalyzer:

    def __init__(self):
        pass

    def analyze(self, audio_path):
        """
        Analyze uploaded audio file
        """

        y, sr = librosa.load(audio_path, sr=None)

        # Pitch
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)

        pitch_values = pitches[pitches > 0]

        if len(pitch_values) == 0:
            avg_pitch = 0
        else:
            avg_pitch = float(np.mean(pitch_values))

        # Energy
        rms = librosa.feature.rms(y=y)[0]
        energy = float(np.mean(rms))

        # Zero Crossing Rate
        zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)))

        # Tempo
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)

        # Stress Score
        stress = self.calculate_stress(avg_pitch, energy, zcr)

        return {
            "pitch": round(avg_pitch, 2),
            "energy": round(energy, 3),
            "tempo": round(float(tempo), 2),
            "zcr": round(zcr, 3),
            "stress_level": stress["level"],
            "score": stress["score"]
        }

    def calculate_stress(self, pitch, energy, zcr):

        score = 100

        if pitch > 230:
            score -= 15

        elif pitch < 90:
            score -= 15

        if energy < 0.03:
            score -= 20

        if zcr > 0.12:
            score -= 15

        score = max(0, min(score, 100))

        if score >= 80:
            level = "Low Stress"

        elif score >= 60:
            level = "Moderate Stress"

        else:
            level = "High Stress"

        return {
            "score": score,
            "level": level
        }