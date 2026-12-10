import dataclasses
import json
import os
from collections import defaultdict

import click
import typing_extensions


@dataclasses.dataclass
class Message:
    path: str
    line: int
    column: int
    code: str
    text: str
    level: str  # (error, warning, notice)


# NOTE(krishan711): only local runs exit with this; runs that write an --output-file leave the status to whatever reads the annotations, so CI steps after them still run
def is_failing(messages: list[Message]) -> bool:
    return any(message.level in ('error', 'warning') for message in messages)


class MessageParser:
    def parse_messages(self, rawMessages: list[str]) -> list[Message]:
        raise NotImplementedError


class KibaReporter:
    def create_output(self, messages: list[Message]) -> str:
        raise NotImplementedError


class GitHubAnnotationsReporter(KibaReporter):
    @typing_extensions.override
    def create_output(self, messages: list[Message]) -> str:
        annotations = []
        for message in messages:
            annotation = {
                'path': os.path.relpath(message.path) if message.path else '<unknown>',
                'start_line': message.line,
                'end_line': message.line,
                'start_column': message.column,
                'end_column': message.column,
                'message': f'[{message.code}] {message.text}',
                'annotation_level': 'notice' if message.level == 'notice' else ('warning' if message.level == 'warning' else 'failure'),
            }
            annotations.append(annotation)
        return json.dumps(annotations)


class PrettyReporter(KibaReporter):
    @staticmethod
    def get_summary(errorCount: int, warningCount: int) -> str:
        summary = ''
        if errorCount:
            summary += click.style(f'{errorCount} errors', fg='red')
        if warningCount:
            summary = f'{summary} and ' if summary else ''
            summary += click.style(f'{warningCount} warnings', fg='yellow')
        return summary

    @typing_extensions.override
    def create_output(self, messages: list[Message]) -> str:
        fileMessageMap = defaultdict(list)
        for message in messages:
            fileMessageMap[os.path.relpath(message.path) if message.path else '<unknown>'].append(message)
        totalErrorCount = 0
        totalWarningCount = 0
        outputs = []
        for filePath, fileMessages in fileMessageMap.items():
            fileOutputs = []
            for message in fileMessages:
                location = click.style(f'{filePath}:{message.line}:{message.column}', fg='bright_black')
                color = 'white' if message.level == 'notice' else ('yellow' if message.level == 'warning' else 'red')
                fileOutputs.append(f'{location} [{click.style(message.code, fg=color)}] {message.text}')
            errorCount = sum(1 for message in fileMessages if message.level == 'error')
            totalErrorCount += errorCount
            warningCount = sum(1 for message in fileMessages if message.level == 'warning')
            totalWarningCount += warningCount
            fileOutputString = '\n'.join(fileOutputs)
            outputs.append(f'{self.get_summary(errorCount, warningCount)} in {filePath}\n{fileOutputString}\n')
        output = '\n'.join(outputs)
        output += f'\nFailed due to {self.get_summary(totalErrorCount, totalWarningCount)}.' if (totalErrorCount or totalWarningCount) else click.style('Passed.', fg='green')
        return output
