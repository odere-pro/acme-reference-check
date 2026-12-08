"""Mask personal data before the model. Only masked text may cross the gateway."""

from privacy.mask import Identity, Masked, has_personal_data, mask

__all__ = ["Identity", "Masked", "has_personal_data", "mask"]
