from shared_kernel.settings import get_settings


async def enforce_size_guard(file_size: int) -> None:
    limit = get_settings().max_file_size_mb * 1024 * 1024
    if file_size > limit:
        raise ValueError(f"Размер файла превышает {get_settings().max_file_size_mb} МБ")

    if file_size <= 0:
        raise ValueError("Файл пустой или повреждён")
