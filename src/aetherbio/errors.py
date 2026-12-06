"""Stable public error taxonomy for SDK, CLI and local API."""
class AetherBioError(ValueError):
    exit_code=2
class ValidationError(AetherBioError):pass
class UnsupportedFeature(AetherBioError):exit_code=3
class BackendUnavailable(UnsupportedFeature):pass
class NumericalFailure(AetherBioError):exit_code=4
class ResourceLimit(AetherBioError):exit_code=5
class Cancelled(ResourceLimit):pass
class RevisionConflict(AetherBioError):exit_code=6
class ArtifactCorrupt(AetherBioError):exit_code=6
