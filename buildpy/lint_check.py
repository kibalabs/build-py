import json
import os
import subprocess
import sys
import typing

import click

from buildpy.util import GitHubAnnotationsReporter
from buildpy.util import Message
from buildpy.util import MessageParser
from buildpy.util import PrettyReporter
from buildpy.util import is_failing


class RuffLocation(typing.TypedDict):
    row: int
    column: int


class RuffMessage(typing.TypedDict):
    filename: str
    location: RuffLocation
    code: str
    message: str


class RuffMessageParser(MessageParser):
    def parse_json_messages(self, rawMessages: list[RuffMessage]) -> list[Message]:
        output: list[Message] = [
            Message(
                path=rawMessage['filename'],
                line=rawMessage['location']['row'],
                column=rawMessage['location']['column'],
                code=rawMessage['code'],
                text=rawMessage['message'],
                level='error',
            )
            for rawMessage in rawMessages
        ]
        return output


@click.command()
@click.argument('targets', nargs=-1)
@click.option('-o', '--output-file', 'outputFilename', required=False, type=str)
@click.option('-f', '--output-format', 'outputFormat', required=False, type=str, default='pretty')
@click.option('-c', '--config-file-path', 'configFilePath', required=False, type=str)
@click.option('-x', '--fix', 'shouldFix', default=False, is_flag=True)
def run(targets: list[str], outputFilename: str, outputFormat: str, configFilePath: str, shouldFix: bool) -> None:
    currentDirectory = os.path.dirname(os.path.realpath(__file__))
    configFilePath = configFilePath or f'{currentDirectory}/pyproject.toml'
    messages: list[Message] = []
    rawMessages: list[RuffMessage] = []
    command = f'ruff check --output-format json --config {configFilePath} {"--fix" if shouldFix else ""} {" ".join(targets)}'
    try:
        subprocess.check_output(command, stderr=subprocess.DEVNULL, shell=True)  # noqa: S602
    except subprocess.CalledProcessError as exception:
        rawMessages = typing.cast(list[RuffMessage], json.loads(typing.cast(bytes, exception.output).decode()))
    ruffMessageParser = RuffMessageParser()
    messages += ruffMessageParser.parse_json_messages(rawMessages=rawMessages)
    command2 = f'ruff format {"--check" if not shouldFix else ""} --config {configFilePath} {" ".join(targets)}'
    try:
        subprocess.check_output(command2, stderr=subprocess.STDOUT, shell=True)  # noqa: S602
    except subprocess.CalledProcessError as exception:
        for line in exception.output.decode().split('\n'):
            if line.startswith('Would reformat: '):
                filePath = line.replace('Would reformat: ', '', 1)
                messages.append(
                    Message(
                        path=filePath,
                        line=0,
                        column=0,
                        code='format',
                        text='File needs to be formatted',
                        level='error',
                    ),
                )
    reporter = GitHubAnnotationsReporter() if outputFormat == 'annotations' else PrettyReporter()
    output = reporter.create_output(messages=messages)
    if outputFilename:
        with open(outputFilename, 'w') as outputFile:
            outputFile.write(output)
    else:
        print(output)  # noqa: T201
        if is_failing(messages=messages):
            sys.exit(1)


if __name__ == '__main__':
    run()
