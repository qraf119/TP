from pathlib import Path
import pandas as pd

DATASET_FILE = "dataset.csv"
REPORT_FILE = "report.txt"


class DatasetAnalyzer:
    

    def __init__(self, filename=DATASET_FILE):
        self.filename = Path(filename)
        self.df = None

    def load_dataset(self):
        

        if self.df is not None:
            return self.df

        if not self.filename.exists():
            raise FileNotFoundError(
                f"Файл '{self.filename}' не найден."
            )

        self.df = pd.read_csv(self.filename)

        return self.df

    def dataset_shape(self):

        rows, cols = self.df.shape

        return [
            "РАЗМЕР НАБОРА ДАННЫХ",
            f"Строк : {rows}",
            f"Столбцов : {cols}"
        ]

    def dataframe_info(self):

        result = [
            "",
            "=" * 60,
            "СТРУКТУРА DATAFRAME",
            "=" * 60
        ]

        for column in self.df.columns:
            dtype = self.df[column].dtype

            not_null = self.df[column].count()

            result.append(
                f"{column:<25} "
                f"{str(dtype):<10} "
                f"непустых: {not_null}"
            )

        return result

    def missing_values(self):

        result = [
            "",
            "=" * 60,
            "ПРОПУЩЕННЫЕ ЗНАЧЕНИЯ",
            "=" * 60
        ]

        missing = self.df.isnull().sum()

        for column, value in missing.items():
            result.append(f"{column:<25} {value}")

        return result

    def numeric_statistics(self):

        result = [
            "",
            "=" * 60,
            "СТАТИСТИКА ЧИСЛОВЫХ ПРИЗНАКОВ",
            "=" * 60
        ]

        numeric = self.df.select_dtypes(
            include=["int64", "float64"]
        )

        for column in numeric.columns:
            result.append("")
            result.append(column)

            result.append(
                f"Среднее               : {numeric[column].mean():.2f}"
            )

            result.append(
                f"Медиана               : {numeric[column].median():.2f}"
            )

            result.append(
                f"Стандартное отклонение: {numeric[column].std():.2f}"
            )

            result.append(
                f"Минимум               : {numeric[column].min()}"
            )

            result.append(
                f"Максимум              : {numeric[column].max()}"
            )

        return result

    def categorical_statistics(self):

        result = [
            "",
            "=" * 60,
            "ЧАСТОТНЫЕ РАСПРЕДЕЛЕНИЯ",
            "=" * 60
        ]

        categorical = self.df.select_dtypes(
            include=["object"]
        )

        for column in categorical.columns:

            result.append("")
            result.append(column)

            counts = self.df[column].value_counts()

            for value, amount in counts.items():
                result.append(
                    f"{value:<35} {amount}"
                )

        return result

    def build_report(self):

        report = []

        report.extend(self.dataset_shape())

        report.extend(self.dataframe_info())

        report.extend(self.missing_values())

        report.extend(self.numeric_statistics())

        report.extend(self.categorical_statistics())

        return report

    def save_report(self, filename=REPORT_FILE):

        report = self.build_report()

        with open(filename,
                  "w",
                  encoding="utf-8") as file:
            for line in report:
                file.write(line + "\n")

        return report

    def print_report(self):

        report = self.save_report()

        print()

        print("=" * 60)
        print("ОТЧЕТ ПО НАБОРУ ДАННЫХ")
        print("=" * 60)

        for line in report:
            print(line)

        print()
        print(f"Отчет сохранен в файл '{REPORT_FILE}'")


_analyzer = DatasetAnalyzer()


def load_dataset():
    return _analyzer.load_dataset()


def main():
    try:

        _analyzer.load_dataset()

        _analyzer.print_report()

    except Exception as error:

        print()
        print("Ошибка:")
        print(error)


if __name__ == "__main__":
    main()
