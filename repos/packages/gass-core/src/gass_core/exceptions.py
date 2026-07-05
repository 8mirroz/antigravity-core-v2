from __future__ import annotations


class GASSBaseError(RuntimeError):
    """Base error for GASS Core. All errors carry a stable machine-readable code."""

    def __init__(self, message: str, *, code: str = "GASS_ERROR"):
        super().__init__(message)
        self.code = code

    def __str__(self) -> str:
        return f"[{self.code}] {super().__str__()}"


class AssetDownloadError(GASSBaseError):
    code = "ASSET_DOWNLOAD_FAILED"

    def __init__(self, message: str):
        super().__init__(message, code=self.code)


class DuplicateAssetError(GASSBaseError):
    code = "DUPLICATE_ASSET"

    def __init__(self, message: str, *, existing_path: str | None = None):
        super().__init__(message, code=self.code)
        self.existing_path = existing_path


class UnsafeZipError(GASSBaseError):
    code = "UNSAFE_ZIP"

    def __init__(self, message: str):
        super().__init__(message, code=self.code)


class DryRunOnlyError(GASSBaseError):
    code = "DRY_RUN_ONLY"

    def __init__(self, message: str = "Operation is dry-run only; no mutations performed"):
        super().__init__(message, code=self.code)


class OrganizationError(GASSBaseError):
    code = "ORGANIZATION_FAILED"

    def __init__(self, message: str):
        super().__init__(message, code=self.code)


class RegistryError(GASSBaseError):
    code = "REGISTRY_ERROR"

    def __init__(self, message: str):
        super().__init__(message, code=self.code)
