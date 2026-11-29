"""The report of the check after the editor."""

from pathlib import Path

from recipe_menu.app import Context
from recipe_menu.commands.check import check_recipe, problem_block
from recipe_menu.commands.edit.messages import (
    CHECKED_CLEAN,
    CHECKED_PROBLEMS,
    CHECKED_WARNINGS,
    EDIT_AGAIN,
    ERROR_COUNT,
    FIX_AND_CHECK,
    WARNING_COUNT,
)
from recipe_menu.datafile import Problem, Severity
from recipe_menu.lang import BiText
from recipe_menu.text import and_list


def _count_line(context: Context, recipe_id: str, errors: list[Problem], warnings: int) -> str:
    """Writes the count line of the report.

    Args:
        context: The language.
        recipe_id: The ID of the recipe.
        errors: The errors of the check.
        warnings: The number of warnings.

    Returns:
        ``CHECKED_CLEAN``, ``CHECKED_WARNINGS``, or ``CHECKED_PROBLEMS``.
    """
    if not errors and not warnings:
        return CHECKED_CLEAN.render(context.lang, id=recipe_id)
    warning_count = WARNING_COUNT.pick(warnings).to_bitext(count=warnings)
    if not errors:
        return CHECKED_WARNINGS.render(context.lang, id=recipe_id, warnings=warning_count)
    counts: list[BiText] = [ERROR_COUNT.pick(len(errors)).to_bitext(count=len(errors))]
    if warnings:
        counts.append(warning_count)
    return CHECKED_PROBLEMS.render(context.lang, id=recipe_id, problems=and_list(counts))


def report_check(context: Context, recipe_id: str, path: Path) -> int:
    """Checks the recipe with ``check_recipe`` and writes the report to ``context.out``.

    The report is an empty line, the count line, the blocks of the errors and then of the
    warnings, and, after an error, the closing line.

    Args:
        context: The language, the data folder, and the output stream.
        recipe_id: The ID of the recipe.
        path: The full path of the recipe's file.

    Returns:
        1 when the check found an error, and 0 otherwise.
    """
    problems = check_recipe(context.folder, recipe_id)
    errors = [problem for problem in problems if problem.severity is Severity.ERROR]
    warnings = [problem for problem in problems if problem.severity is Severity.WARNING]
    lines = ["", _count_line(context, recipe_id, errors, len(warnings))]
    lines += [*problem_block(errors, context.lang), *problem_block(warnings, context.lang)]
    if errors:
        own = context.folder.relative(path)
        if all(error.file == own for error in errors):
            lines.append(EDIT_AGAIN.render(context.lang, id=recipe_id))
        else:
            lines.append(FIX_AND_CHECK.render(context.lang))
    context.out.write("".join(f"{line}\n" for line in lines))
    return int(bool(errors))
