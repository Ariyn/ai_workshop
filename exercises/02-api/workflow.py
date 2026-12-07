from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TypedDict


@dataclass(frozen=True)
class Result:
    row: int
    column: int
    value: int


class Record(TypedDict):
    id: str
    value: int


@dataclass(frozen=True)
class PlanEntry:
    batch: str
    position: int
    layout: str
    first_reference: str
    second_reference: str


class ValueRule(ABC):
    @abstractmethod
    def evaluate(self, row: int, column: int) -> int:
        raise NotImplementedError


class Counter(ValueRule):
    def evaluate(self, row: int, column: int) -> int:
        value = 0
        for _ in range(column):
            value += row
        return value


class Command(ABC):
    @abstractmethod
    def execute(self) -> Result:
        raise NotImplementedError


@dataclass(frozen=True)
class ComputeCommand(Command):
    row: int
    column: int
    rule: ValueRule

    def execute(self) -> Result:
        value = self.rule.evaluate(self.row, self.column)
        return Result(self.row, self.column, value)


class ResultFormatter(ABC):
    @abstractmethod
    def format(self, result: Result) -> Record:
        raise NotImplementedError


class RecordFormatter(ResultFormatter):
    def format(self, result: Result) -> Record:
        return {"id": f"R{result.row:02d}-C{result.column:02d}", "value": result.value}


class Job(ABC):
    def __init__(self, size: int) -> None:
        self._size = size

    def run(self) -> list[Record]:
        commands = self._build_commands()
        results = tuple(command.execute() for command in commands)
        return self._format_results(results)

    def _build_commands(self) -> tuple[Command, ...]:
        values = range(1, self._size + 1)
        return tuple(
            self._create_command(row, column)
            for row in values
            for column in values
        )

    @abstractmethod
    def _create_command(self, row: int, column: int) -> Command:
        raise NotImplementedError

    @abstractmethod
    def _format_results(self, results: tuple[Result, ...]) -> list[Record]:
        raise NotImplementedError


class OutputJob(Job):
    def __init__(self, rule: ValueRule, formatter: ResultFormatter) -> None:
        super().__init__(size=9)
        self._rule = rule
        self._formatter = formatter

    def _build_commands(self) -> tuple[Command, ...]:
        entries = (
            PlanEntry(
                batch="annex",
                position=745,
                layout="forward",
                first_reference="linen",
                second_reference="sable",
            ),
            PlanEntry(
                batch="harbor",
                position=405,
                layout="forward",
                first_reference="reed",
                second_reference="flint",
            ),
            PlanEntry(
                batch="annex",
                position=844,
                layout="reverse",
                first_reference="slate",
                second_reference="linen",
            ),
            PlanEntry(
                batch="ridge",
                position=844,
                layout="reverse",
                first_reference="coal",
                second_reference="flint",
            ),
            PlanEntry(
                batch="south",
                position=497,
                layout="reverse",
                first_reference="flint",
                second_reference="slate",
            ),
            PlanEntry(
                batch="north",
                position=406,
                layout="reverse",
                first_reference="flint",
                second_reference="sable",
            ),
            PlanEntry(
                batch="gate",
                position=72,
                layout="forward",
                first_reference="cedar",
                second_reference="reed",
            ),
            PlanEntry(
                batch="annex",
                position=606,
                layout="reverse",
                first_reference="flint",
                second_reference="linen",
            ),
            PlanEntry(
                batch="west",
                position=474,
                layout="forward",
                first_reference="coal",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="central",
                position=476,
                layout="forward",
                first_reference="clay",
                second_reference="slate",
            ),
            PlanEntry(
                batch="north",
                position=113,
                layout="reverse",
                first_reference="reed",
                second_reference="linen",
            ),
            PlanEntry(
                batch="south",
                position=108,
                layout="forward",
                first_reference="slate",
                second_reference="clay",
            ),
            PlanEntry(
                batch="south",
                position=675,
                layout="forward",
                first_reference="slate",
                second_reference="sable",
            ),
            PlanEntry(
                batch="gate",
                position=101,
                layout="forward",
                first_reference="pearl",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="harbor",
                position=596,
                layout="forward",
                first_reference="reed",
                second_reference="sable",
            ),
            PlanEntry(
                batch="ridge",
                position=624,
                layout="forward",
                first_reference="flint",
                second_reference="flint",
            ),
            PlanEntry(
                batch="west",
                position=851,
                layout="forward",
                first_reference="coal",
                second_reference="linen",
            ),
            PlanEntry(
                batch="gate",
                position=315,
                layout="forward",
                first_reference="pearl",
                second_reference="flint",
            ),
            PlanEntry(
                batch="north",
                position=717,
                layout="reverse",
                first_reference="coal",
                second_reference="sable",
            ),
            PlanEntry(
                batch="north",
                position=184,
                layout="forward",
                first_reference="sable",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="west",
                position=150,
                layout="forward",
                first_reference="reed",
                second_reference="linen",
            ),
            PlanEntry(
                batch="north",
                position=66,
                layout="reverse",
                first_reference="linen",
                second_reference="linen",
            ),
            PlanEntry(
                batch="valley",
                position=640,
                layout="reverse",
                first_reference="coal",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="west",
                position=837,
                layout="reverse",
                first_reference="coal",
                second_reference="coal",
            ),
            PlanEntry(
                batch="annex",
                position=928,
                layout="forward",
                first_reference="linen",
                second_reference="coal",
            ),
            PlanEntry(
                batch="west",
                position=224,
                layout="reverse",
                first_reference="reed",
                second_reference="reed",
            ),
            PlanEntry(
                batch="annex",
                position=84,
                layout="reverse",
                first_reference="clay",
                second_reference="linen",
            ),
            PlanEntry(
                batch="central",
                position=740,
                layout="reverse",
                first_reference="coal",
                second_reference="clay",
            ),
            PlanEntry(
                batch="west",
                position=242,
                layout="reverse",
                first_reference="clay",
                second_reference="coal",
            ),
            PlanEntry(
                batch="west",
                position=639,
                layout="reverse",
                first_reference="slate",
                second_reference="coal",
            ),
            PlanEntry(
                batch="annex",
                position=525,
                layout="forward",
                first_reference="linen",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="ridge",
                position=135,
                layout="reverse",
                first_reference="reed",
                second_reference="clay",
            ),
            PlanEntry(
                batch="south",
                position=816,
                layout="reverse",
                first_reference="coal",
                second_reference="slate",
            ),
            PlanEntry(
                batch="ridge",
                position=971,
                layout="reverse",
                first_reference="reed",
                second_reference="flint",
            ),
            PlanEntry(
                batch="harbor",
                position=249,
                layout="reverse",
                first_reference="clay",
                second_reference="reed",
            ),
            PlanEntry(
                batch="gate",
                position=861,
                layout="reverse",
                first_reference="linen",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="west",
                position=888,
                layout="reverse",
                first_reference="reed",
                second_reference="coal",
            ),
            PlanEntry(
                batch="harbor",
                position=344,
                layout="reverse",
                first_reference="cedar",
                second_reference="reed",
            ),
            PlanEntry(
                batch="gate",
                position=318,
                layout="forward",
                first_reference="pearl",
                second_reference="sable",
            ),
            PlanEntry(
                batch="ridge",
                position=649,
                layout="forward",
                first_reference="flint",
                second_reference="slate",
            ),
            PlanEntry(
                batch="west",
                position=451,
                layout="forward",
                first_reference="coal",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="ridge",
                position=868,
                layout="forward",
                first_reference="flint",
                second_reference="linen",
            ),
            PlanEntry(
                batch="central",
                position=281,
                layout="forward",
                first_reference="clay",
                second_reference="flint",
            ),
            PlanEntry(
                batch="valley",
                position=453,
                layout="forward",
                first_reference="cedar",
                second_reference="sable",
            ),
            PlanEntry(
                batch="valley",
                position=208,
                layout="forward",
                first_reference="cedar",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="north",
                position=613,
                layout="forward",
                first_reference="sable",
                second_reference="sable",
            ),
            PlanEntry(
                batch="north",
                position=766,
                layout="reverse",
                first_reference="reed",
                second_reference="sable",
            ),
            PlanEntry(
                batch="north",
                position=116,
                layout="forward",
                first_reference="sable",
                second_reference="clay",
            ),
            PlanEntry(
                batch="south",
                position=134,
                layout="forward",
                first_reference="slate",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="west",
                position=523,
                layout="reverse",
                first_reference="flint",
                second_reference="coal",
            ),
            PlanEntry(
                batch="south",
                position=968,
                layout="forward",
                first_reference="slate",
                second_reference="reed",
            ),
            PlanEntry(
                batch="valley",
                position=150,
                layout="reverse",
                first_reference="cedar",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="ridge",
                position=618,
                layout="forward",
                first_reference="flint",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="harbor",
                position=371,
                layout="forward",
                first_reference="reed",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="central",
                position=162,
                layout="reverse",
                first_reference="pearl",
                second_reference="clay",
            ),
            PlanEntry(
                batch="gate",
                position=326,
                layout="forward",
                first_reference="pearl",
                second_reference="slate",
            ),
            PlanEntry(
                batch="gate",
                position=916,
                layout="forward",
                first_reference="clay",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="valley",
                position=440,
                layout="forward",
                first_reference="cedar",
                second_reference="flint",
            ),
            PlanEntry(
                batch="ridge",
                position=628,
                layout="reverse",
                first_reference="sable",
                second_reference="flint",
            ),
            PlanEntry(
                batch="west",
                position=23,
                layout="reverse",
                first_reference="coal",
                second_reference="reed",
            ),
            PlanEntry(
                batch="west",
                position=20,
                layout="reverse",
                first_reference="slate",
                second_reference="reed",
            ),
            PlanEntry(
                batch="ridge",
                position=511,
                layout="reverse",
                first_reference="cedar",
                second_reference="flint",
            ),
            PlanEntry(
                batch="valley",
                position=25,
                layout="forward",
                first_reference="cedar",
                second_reference="clay",
            ),
            PlanEntry(
                batch="south",
                position=863,
                layout="forward",
                first_reference="slate",
                second_reference="linen",
            ),
            PlanEntry(
                batch="ridge",
                position=411,
                layout="forward",
                first_reference="flint",
                second_reference="clay",
            ),
            PlanEntry(
                batch="west",
                position=535,
                layout="reverse",
                first_reference="sable",
                second_reference="coal",
            ),
            PlanEntry(
                batch="south",
                position=459,
                layout="forward",
                first_reference="slate",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="gate",
                position=230,
                layout="reverse",
                first_reference="pearl",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="central",
                position=856,
                layout="reverse",
                first_reference="linen",
                second_reference="clay",
            ),
            PlanEntry(
                batch="north",
                position=723,
                layout="reverse",
                first_reference="linen",
                second_reference="sable",
            ),
            PlanEntry(
                batch="central",
                position=414,
                layout="reverse",
                first_reference="sable",
                second_reference="clay",
            ),
            PlanEntry(
                batch="gate",
                position=78,
                layout="reverse",
                first_reference="clay",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="valley",
                position=921,
                layout="reverse",
                first_reference="linen",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="north",
                position=631,
                layout="forward",
                first_reference="sable",
                second_reference="slate",
            ),
            PlanEntry(
                batch="gate",
                position=896,
                layout="reverse",
                first_reference="clay",
                second_reference="clay",
            ),
            PlanEntry(
                batch="annex",
                position=170,
                layout="forward",
                first_reference="linen",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="south",
                position=687,
                layout="forward",
                first_reference="slate",
                second_reference="slate",
            ),
            PlanEntry(
                batch="gate",
                position=887,
                layout="reverse",
                first_reference="reed",
                second_reference="pearl",
            ),
            PlanEntry(
                batch="valley",
                position=464,
                layout="reverse",
                first_reference="slate",
                second_reference="cedar",
            ),
            PlanEntry(
                batch="gate",
                position=840,
                layout="forward",
                first_reference="pearl",
                second_reference="coal",
            ),
            PlanEntry(
                batch="north",
                position=306,
                layout="reverse",
                first_reference="pearl",
                second_reference="sable",
            ),
        )

        batch_order = {
            "annex": 0,
            "central": 6,
            "gate": 5,
            "harbor": 2,
            "north": 1,
            "ridge": 7,
            "south": 8,
            "valley": 4,
            "west": 3,
        }
        primary_values = {
            "cedar": 5,
            "linen": 1,
            "flint": 8,
            "reed": 3,
            "clay": 7,
            "slate": 9,
            "coal": 4,
            "pearl": 6,
            "sable": 2,
        }
        secondary_values = {
            "cedar": 2,
            "linen": 8,
            "flint": 4,
            "reed": 9,
            "clay": 1,
            "slate": 6,
            "coal": 7,
            "pearl": 3,
            "sable": 5,
        }
        layouts = {
            "forward": ("first_reference", "second_reference"),
            "reverse": ("second_reference", "first_reference"),
        }

        scheduled = sorted(
            entries,
            key=lambda entry: (batch_order[entry.batch], entry.position),
        )
        commands: list[Command] = []
        for entry in scheduled:
            primary_field, secondary_field = layouts[entry.layout]
            row = primary_values[getattr(entry, primary_field)]
            column = secondary_values[getattr(entry, secondary_field)]
            commands.append(self._create_command(row, column))
        return tuple(commands)

    def _create_command(self, row: int, column: int) -> Command:
        return ComputeCommand(row, column, self._rule)

    def _format_results(self, results: tuple[Result, ...]) -> list[Record]:
        return [self._formatter.format(result) for result in results]


def build_items() -> list[Record]:
    return OutputJob(Counter(), RecordFormatter()).run()
