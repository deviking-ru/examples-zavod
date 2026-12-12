# export_project.py
import os

def print_files_content(startpath, output_file, exclude_dirs=None):
    """
    Собирает содержимое всех .py файлов в указанной директории и её подкаталогах
    в один текстовый файл.

    :param startpath: Путь к начальной директории.
    :param output_file: Имя выходного файла.
    :param exclude_dirs: Список имён папок для исключения (например, ['.venv', '__pycache__', '.git']).
    """
    if exclude_dirs is None:
        exclude_dirs = ['.venv', '__pycache__', '.git', '.pytest_cache', 'venv', 'env']

    with open(output_file, 'w', encoding='utf-8') as outfile:
        for root, dirs, files in os.walk(startpath):
            # Фильтруем папки, которые нужно исключить
            dirs[:] = [d for d in dirs if d not in exclude_dirs and not d.startswith('.')]
            
            for file in files:
                # Проверяем, что файл имеет расширение .py и не является скрытым
                if file.endswith('.py') and not file.startswith('.'):
                    filepath = os.path.join(root, file)
                    print(f"Processing: {filepath}") # Для отслеживания прогресса
                    try:
                        with open(filepath, 'r', encoding='utf-8') as f:
                            content = f.read()
                    except UnicodeDecodeError:
                        print(f"Warning: Could not decode {filepath} as utf-8, trying cp1251")
                        try:
                            with open(filepath, 'r', encoding='cp1251') as f:
                                content = f.read()
                        except UnicodeDecodeError:
                            print(f"Error: Could not decode {filepath} with utf-8 or cp1251. Skipping.")
                            continue # Пропускаем файл, если не удалось декодировать
                        except Exception as e:
                            print(f"Error reading {filepath}: {e}. Skipping.")
                            continue
                    except Exception as e:
                        print(f"Error reading {filepath}: {e}. Skipping.")
                        continue

                    outfile.write(f"File: {filepath}\n")
                    outfile.write("=" * 40 + "\n")
                    outfile.write(content)
                    outfile.write("\n" + "=" * 40 + "\n\n")
    print(f"Export completed. Output saved to {output_file}")

if __name__ == "__main__":
    # Укажите путь к директории и имя выходного файла
    # '.' означает текущую директорию
    PROJECT_ROOT = '.'
    OUTPUT_FILENAME = 'prj_exams.txt'
    EXCLUDE_FOLDERS = ['.venv', '__pycache__', '.git', '.pytest_cache', 'venv', 'env', 'node_modules', '.vscode', '.idea']

    print_files_content(PROJECT_ROOT, OUTPUT_FILENAME, exclude_dirs=EXCLUDE_FOLDERS)
