"""Unit and integration tests for DoubleSlitSimulationService."""

import random
import unittest
from src.services.models import SimulationConfig
from src.services.simulation_service import DoubleSlitSimulationService
from src.services.validators import ValidationError


class TestDoubleSlitSimulationService(unittest.TestCase):
    """Test suite verifying end-to-end physics stepping and state management."""

    def test_init_and_default_config(self) -> None:
        service = DoubleSlitSimulationService(rng=random.Random(123))
        self.assertEqual(service.config.num_slits, 2)
        self.assertEqual(service.total_particles, 0)

    def test_step_quantum_mode(self) -> None:
        cfg = SimulationConfig(
            grid_width=50,
            grid_height=40,
            barrier_x=20,
            screen_x=44,
            num_slits=2,
            detector_active=False,
            emission_rate=4,
        )
        service = DoubleSlitSimulationService(config=cfg, rng=random.Random(42))
        snap = service.step(num_substeps=5)

        self.assertEqual(snap.time_step, 5)
        self.assertEqual(snap.total_particles, 4)
        self.assertEqual(len(snap.recent_impacts), 4)
        self.assertEqual(len(snap.screen_intensity), 40)
        self.assertEqual(len(snap.wave_field), 40)
        self.assertEqual(len(snap.wave_field[0]), 50)
        self.assertFalse(snap.detector_active)

    def test_step_detector_active_classical_mode(self) -> None:
        cfg = SimulationConfig(
            grid_width=50,
            grid_height=40,
            barrier_x=20,
            screen_x=44,
            num_slits=2,
            detector_active=True,
            emission_rate=10,
        )
        service = DoubleSlitSimulationService(config=cfg, rng=random.Random(7))
        snap = service.step(num_substeps=2)

        self.assertTrue(snap.detector_active)
        self.assertEqual(snap.total_particles, 10)
        # Classical profile should be strictly positive across the screen
        self.assertTrue(all(v > 0.0 for v in snap.screen_intensity))

    def test_update_config_and_single_slit(self) -> None:
        service = DoubleSlitSimulationService(rng=random.Random(1))
        new_cfg = SimulationConfig(
            grid_width=60,
            grid_height=40,
            barrier_x=22,
            screen_x=52,
            num_slits=1,
            slit_width=6,
            emission_rate=0,
        )
        service.update_config(new_cfg)
        snap = service.step(num_substeps=2)

        self.assertEqual(snap.num_slits, 1)
        self.assertEqual(snap.grid_width, 60)
        self.assertEqual(snap.total_particles, 0)
        self.assertEqual(len(snap.recent_impacts), 0)

    def test_reset_and_validation_errors(self) -> None:
        service = DoubleSlitSimulationService()
        service.step(num_substeps=3)
        self.assertGreater(service.total_particles, 0)

        service.reset()
        self.assertEqual(service.total_particles, 0)

        with self.assertRaises(ValueError):
            service.step(num_substeps=0)
        with self.assertRaises(ValueError):
            service.step(num_substeps=True)  # type: ignore
        with self.assertRaises(ValidationError):
            service.update_config(SimulationConfig(wavelength=999.0))


if __name__ == "__main__":
    unittest.main()