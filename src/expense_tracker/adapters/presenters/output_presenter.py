import json
from dataclasses import asdict, is_dataclass
from datetime import date
from decimal import Decimal
from typing import Any


class OutputPresenter:
    def present(
        self,
        data: Any,
        output_format: str = "text",
    ) -> str:
        serializable_data = self._to_serializable(data)

        if output_format == "json":
            return json.dumps(
                serializable_data,
                ensure_ascii=False,
                indent=2,
            )

        if output_format == "text":
            return self._to_text(serializable_data)

        raise ValueError("Output format must be 'text' or 'json'.")

    def _to_serializable(self, value: Any) -> Any:
        if is_dataclass(value):
            return self._to_serializable(asdict(value))

        if isinstance(value, Decimal):
            return str(value)

        if isinstance(value, date):
            return value.isoformat()

        if isinstance(value, dict):
            return {key: self._to_serializable(item) for key, item in value.items()}

        if isinstance(value, list):
            return [self._to_serializable(item) for item in value]

        return value

    def _to_text(
        self,
        value: Any,
        indent: int = 0,
    ) -> str:
        prefix = " " * indent

        if isinstance(value, dict):
            lines = []

            for key, item in value.items():
                label = key.replace("_", " ").title()

                if isinstance(item, (dict, list)):
                    lines.append(f"{prefix}{label}:")
                    lines.append(self._to_text(item, indent + 2))
                else:
                    lines.append(f"{prefix}{label}: {item}")

            return "\n".join(lines)

        if isinstance(value, list):
            lines = []

            for index, item in enumerate(value, start=1):
                lines.append(f"{prefix}- Item {index}:")
                lines.append(self._to_text(item, indent + 2))

            return "\n".join(lines)

        return f"{prefix}{value}"
