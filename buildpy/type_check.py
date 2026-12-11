import re
import subprocess
import sys
import typing

import click
import typing_extensions

from buildpy.util import GitHubAnnotationsReporter
from buildpy.util import Message
from buildpy.util import MessageParser
from buildpy.util import PrettyReporter
from buildpy.util import is_failing


class TyMessageParser(MessageParser):
    @typing_extensions.override
    def parse_messages(self, rawMessages: list[str]) -> list[Message]:
        output: list[Message] = []
        for rawMessage in rawMessages:
            message = rawMessage.strip()
            if not message:
                continue
            match = re.match(r'(.*):(\d+):(\d+): (error|warning|info)\[([^\]]+)\] (.*)', message)
            if match:
                level = match.group(4)
                output.append(
                    Message(
                        path=match.group(1),
                        line=int(match.group(2)),
                        column=int(match.group(3)),
                        code=match.group(5),
                        text=match.group(6).strip(),
                        # NOTE(krishan711): ty warnings are failures too: the CI annotations reporter only fails a check on errors, so warnings would otherwise pass CI while failing locally
                        level='notice' if level == 'info' else 'error',
                    ),
                )
        return output


# NOTE(krishan711): ty's equivalents of the strict mypy settings build-py used before ty (https://docs.astral.sh/ty/coming-from-mypy-or-pyright/), plus rules mypy never had: unsound-assignment and unsound-yield (Any leaking in from untyped code), missing-override-decorator and blanket-ignore-comment
STRICT_TY_RULES = [
    'blanket-ignore-comment',
    'dynamic-function-decorator-return',
    'missing-override-decorator',
    'missing-type-argument',
    'redundant-cast',
    'unsound-assignment',
    'unsound-return',
    'unsound-yield',
    'unused-ignore-comment',
    'unused-type-ignore-comment',
    'missing-direct-dependency',
]


@click.command()
@click.argument('targets', nargs=-1)
@click.option('-o', '--output-file', 'outputFilename', required=False, type=str)
@click.option('-f', '--output-format', 'outputFormat', required=False, type=str, default='pretty')
@click.option('-c', '--config-file-path', 'configFilePath', required=False, type=str)
def run(targets: list[str], outputFilename: str, outputFormat: str, configFilePath: str) -> None:
    messages: list[str] = []
    # NOTE(krishan711): rules are CLI flags rather than a bundled ty.toml because --config-file replaces the project's own ty config (like environment.extra-paths)
    # NOTE(krishan711): missing-direct-dependency only runs with ty's uv integration, which reads the declared dependencies from uv
    configArgs = f'--config-file {configFilePath}' if configFilePath else ' '.join([*(f'--error {rule}' for rule in STRICT_TY_RULES), "--config 'project-manager.project=\"uv\"'"])
    command = f'ty check --output-format concise {configArgs} {" ".join(targets)}'
    try:
        subprocess.check_output(command, stderr=subprocess.STDOUT, shell=True)  # noqa: S602
    except subprocess.CalledProcessError as exception:
        messages = typing.cast(bytes, exception.output).decode().split('\n')
    parsedMessages = TyMessageParser().parse_messages(rawMessages=messages)
    reporter = GitHubAnnotationsReporter() if outputFormat == 'annotations' else PrettyReporter()
    output = reporter.create_output(messages=parsedMessages)
    if outputFilename:
        with open(outputFilename, 'w') as outputFile:
            outputFile.write(output)
    else:
        print(output)  # noqa: T201
        if is_failing(messages=parsedMessages):
            sys.exit(1)


if __name__ == '__main__':
    run()
