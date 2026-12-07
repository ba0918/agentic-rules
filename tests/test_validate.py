import shutil

import pytest

import validate


def rules_of(violations):
    return sorted(v.rule for v in violations)


def edit_file(repo, relative_path, old, new):
    """Rewrite one spelling inside a fixture file, leaving everything else intact."""
    target = repo / relative_path
    target.write_text(target.read_text().replace(old, new))


def rename_skill(repo, old_name, new_name):
    """Rename a skill everywhere it is spelled, so only the new name is under test."""
    skills = repo / "skills"
    (skills / old_name).rename(skills / new_name)
    skill_md = skills / new_name / "SKILL.md"
    skill_md.write_text(
        skill_md.read_text().replace(f"name: {old_name}", f"name: {new_name}")
    )


def test_repository_following_every_convention_reports_no_violations(conforming_repo):
    assert validate.validate_repository(conforming_repo) == []


def test_name_field_disagreeing_with_its_directory_name_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    skill_md.write_text(
        skill_md.read_text().replace("name: ba0918-alpha", "name: ba0918-renamed")
    )

    assert rules_of(validate.validate_repository(conforming_repo)) == ["name-mismatch"]


def test_skill_name_missing_the_owner_prefix_is_reported(conforming_repo):
    rename_skill(conforming_repo, "ba0918-alpha", "alpha")

    assert rules_of(validate.validate_repository(conforming_repo)) == ["name-prefix"]


@pytest.mark.parametrize(
    "malformed_name",
    ["ba0918-Alpha", "ba0918--alpha", "ba0918-alpha-", "ba0918-alpha_one"],
)
def test_skill_name_outside_the_permitted_character_grammar_is_reported(
    conforming_repo, malformed_name
):
    rename_skill(conforming_repo, "ba0918-alpha", malformed_name)

    assert rules_of(validate.validate_repository(conforming_repo)) == ["name-charset"]


def test_skill_name_longer_than_the_name_limit_is_reported(conforming_repo):
    rename_skill(conforming_repo, "ba0918-alpha", "ba0918-" + "a" * 58)

    assert rules_of(validate.validate_repository(conforming_repo)) == ["name-length"]


def test_skill_name_at_exactly_the_name_limit_is_accepted(conforming_repo):
    at_limit = "ba0918-" + "a" * 57
    rename_skill(conforming_repo, "ba0918-alpha", at_limit)

    assert len(at_limit) == 64
    assert validate.validate_repository(conforming_repo) == []


def test_skill_without_a_description_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        line
        for line in skill_md.read_text().splitlines()
        if not line.startswith("description:")
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == ["field-missing"]


def test_description_longer_than_the_frontmatter_limit_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    overlong = "d" * 1025
    kept = [
        f"description: {overlong}" if line.startswith("description:") else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "description-length"
    ]


def test_skill_document_longer_than_the_line_limit_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    padding = "\n".join(f"- filler line {n}" for n in range(501))
    skill_md.write_text(skill_md.read_text() + "\n" + padding + "\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == ["line-limit"]


@pytest.mark.parametrize(
    "relative_path", ["SKILL.md", "references/notes.md"]
)
def test_reference_escaping_the_skill_directory_is_reported(
    conforming_repo, relative_path
):
    target = conforming_repo / "skills" / "ba0918-beta" / relative_path
    target.write_text(target.read_text() + "\nSee [shared](../ba0918-alpha/SKILL.md).\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "external-reference"
    ]


@pytest.mark.parametrize(
    "escaping_link",
    [
        "[shared](..\\ba0918-alpha\\SKILL.md)",
        "[shared](/home/someone/dotfiles/ai/shared/design-principles.md)",
        "[shared](~/.claude/skills/ba0918-alpha/SKILL.md)",
        "[shared](C:\\skills\\ba0918-alpha\\SKILL.md)",
    ],
)
def test_link_target_outside_the_skill_directory_is_reported(
    conforming_repo, escaping_link
):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(target.read_text() + f"\nSee {escaping_link}.\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "external-reference"
    ]


def test_reference_definition_pointing_outside_the_skill_directory_is_reported(
    conforming_repo,
):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(
        target.read_text()
        + "\n[shared]: /home/someone/dotfiles/ai/shared/design-principles.md\n"
    )

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "external-reference"
    ]


def test_prose_naming_an_installation_path_is_not_reported_as_a_reference(
    conforming_repo,
):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(
        target.read_text()
        + "\nSkills are installed into `~/.claude/skills/` or /usr/share/skills.\n"
    )

    assert validate.validate_repository(conforming_repo) == []


def test_link_to_an_external_url_is_accepted(conforming_repo):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(
        target.read_text() + "\nSee the [specification](https://agentskills.io).\n"
    )

    assert validate.validate_repository(conforming_repo) == []


@pytest.mark.parametrize(
    "malformed_routing", ["sometimes", "required", "required:", "always:commit"]
)
def test_routing_value_outside_the_two_permitted_forms_is_reported(
    conforming_repo, malformed_routing
):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    skill_md.write_text(
        skill_md.read_text().replace(
            "ba0918-routing: always", f"ba0918-routing: {malformed_routing}"
        )
    )

    assert rules_of(validate.validate_repository(conforming_repo)) == ["routing-invalid"]


def test_skill_declaring_no_routing_is_accepted(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        line
        for line in skill_md.read_text().splitlines()
        if "ba0918-routing" not in line and line.strip() != "metadata:"
    ]
    skill_md.write_text("\n".join(kept))

    assert validate.validate_repository(conforming_repo) == []


def test_skill_document_without_a_frontmatter_block_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    skill_md.write_text("# Alpha\n\nNo frontmatter at all.\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "frontmatter-missing"
    ]


def test_command_line_run_on_a_conforming_repository_exits_zero(conforming_repo):
    assert validate.main([str(conforming_repo)]) == 0


def test_command_line_run_reports_each_violation_and_exits_nonzero(
    conforming_repo, capsys
):
    skill_md = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    skill_md.write_text(
        skill_md.read_text().replace("name: ba0918-beta", "name: ba0918-renamed")
    )

    exit_code = validate.main([str(conforming_repo)])

    assert exit_code == 1
    assert "name-mismatch" in capsys.readouterr().out


def test_unquoted_frontmatter_value_containing_a_colon_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        'description: Baseline skill. 日本語キーワード: 正常系'
        if line.startswith("description:")
        else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "frontmatter-unquoted-colon"
    ]


def test_frontmatter_value_quoted_only_at_its_edges_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        'description: "Baseline skill" 日本語キーワード: "正常系"'
        if line.startswith("description:")
        else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "frontmatter-unquoted-colon"
    ]


@pytest.mark.parametrize("block_indicator", ["|", ">", "|-", ">-", "|+", ">2"])
def test_description_written_as_a_block_scalar_is_reported(
    conforming_repo, block_indicator
):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    overlong = "d" * 2000
    kept = [
        f"description: {block_indicator}\n  {overlong}"
        if line.startswith("description:")
        else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "frontmatter-blockscalar"
    ]


def edit_manifest(repo, old, new):
    edit_file(repo, ".claude-plugin/marketplace.json", old, new)


def test_unparseable_manifest_is_reported_as_unreadable(conforming_repo):
    (conforming_repo / ".claude-plugin" / "marketplace.json").write_text("{ not json")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "marketplace-unreadable"
    ]


def test_absent_manifest_is_reported_as_unreadable(conforming_repo):
    (conforming_repo / ".claude-plugin" / "marketplace.json").unlink()

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "marketplace-unreadable"
    ]


def test_skill_directory_without_a_skill_document_is_reported(conforming_repo):
    (conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md").unlink()

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "skill-md-missing"
    ]


def test_skill_without_a_name_field_is_reported(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        line for line in skill_md.read_text().splitlines() if not line.startswith("name:")
    ]
    skill_md.write_text("\n".join(kept))

    assert rules_of(validate.validate_repository(conforming_repo)) == ["field-missing"]


def test_skill_document_at_exactly_the_line_limit_is_accepted(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    lines = skill_md.read_text().splitlines()
    lines += [f"- filler line {n}" for n in range(500 - len(lines))]
    skill_md.write_text("\n".join(lines) + "\n")

    assert len(skill_md.read_text().splitlines()) == 500
    assert validate.validate_repository(conforming_repo) == []


def test_description_at_exactly_the_character_limit_is_accepted(conforming_repo):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    at_limit = "d" * 1024
    kept = [
        f'description: "{at_limit}"' if line.startswith("description:") else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    assert validate.validate_repository(conforming_repo) == []


def test_file_symlinked_outside_the_repository_is_not_read(conforming_repo, tmp_path):
    outside = tmp_path / "outside.md"
    outside.write_text("content that would violate self-containment: ../elsewhere\n")
    link = conforming_repo / "skills" / "ba0918-beta" / "references" / "linked.md"
    link.symlink_to(outside)

    assert validate.validate_repository(conforming_repo) == []


def test_command_line_run_on_a_path_that_is_not_a_directory_exits_two(tmp_path):
    assert validate.main([str(tmp_path / "does-not-exist")]) == 2


def add_escaping_reference(repo):
    """Append an escaping link to a fixture file and return its 1-based line number."""
    target = repo / "skills" / "ba0918-beta" / "references" / "notes.md"
    text = target.read_text()
    target.write_text(text + "\nSee [shared](../ba0918-alpha/SKILL.md).\n")
    return len(text.splitlines()) + 2


def test_reference_violation_carries_the_file_and_line_it_was_found_on(conforming_repo):
    line_number = add_escaping_reference(conforming_repo)

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.path, violation.line) == (
        "skills/ba0918-beta/references/notes.md",
        line_number,
    )


def test_frontmatter_violation_carries_the_file_and_line_it_was_found_on(
    conforming_repo,
):
    skill_md = conforming_repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        "description: Baseline skill. 日本語キーワード: 正常系"
        if line.startswith("description:")
        else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.path, violation.line) == ("skills/ba0918-alpha/SKILL.md", 3)


def test_command_line_run_prints_a_located_violation_as_path_and_line(
    conforming_repo, capsys
):
    line_number = add_escaping_reference(conforming_repo)

    validate.main([str(conforming_repo)])

    assert (
        f"skills/ba0918-beta/references/notes.md:{line_number}: external-reference: "
        in capsys.readouterr().out
    )


@pytest.mark.parametrize(
    "manifest_json",
    [
        '[]',
        '{"plugins": 5}',
        '{"plugins": "./skills/ba0918-alpha"}',
        '{"plugins": {"not": "a list"}}',
        '{"plugins": ["not a mapping"]}',
    ],
)
def test_structurally_invalid_manifest_is_reported_without_crashing(
    conforming_repo, manifest_json
):
    (conforming_repo / ".claude-plugin" / "marketplace.json").write_text(manifest_json)

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "marketplace-unreadable"
    ]


@pytest.mark.parametrize(
    "removed",
    ['"name": "fixture-marketplace",', '"name": "fixture-rules",', '"source": "./",'],
)
def test_manifest_missing_an_identity_field_is_reported(conforming_repo, removed):
    edit_manifest(conforming_repo, removed, "")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "marketplace-metadata"
    ]


def test_plugin_manifest_version_disagreeing_with_the_canonical_one_is_reported(
    conforming_repo,
):
    edit_file(
        conforming_repo, ".claude-plugin/plugin.json", '"version": "0.1.0"', '"version": "0.2.0"'
    )

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "version-sync-plugin"
    ]


def test_package_manifest_version_disagreeing_with_the_canonical_one_is_reported(
    conforming_repo,
):
    edit_file(conforming_repo, "package.json", '"version": "0.1.0"', '"version": "0.2.0"')

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "version-sync-package"
    ]


def test_latest_changelog_release_disagreeing_with_the_canonical_version_is_reported(
    conforming_repo,
):
    edit_file(conforming_repo, "CHANGELOG.md", "## [0.1.0]", "## [0.2.0]")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "version-sync-changelog"
    ]


def test_changelog_version_violation_carries_the_heading_it_was_found_on(
    conforming_repo,
):
    edit_file(conforming_repo, "CHANGELOG.md", "## [0.1.0]", "## [0.2.0]")

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.path, violation.line) == ("CHANGELOG.md", 5)


def test_changelog_holding_only_an_unreleased_section_is_accepted(conforming_repo):
    (conforming_repo / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- Something not released yet.\n"
    )

    assert validate.validate_repository(conforming_repo) == []


@pytest.mark.parametrize(
    "absent_manifest", [".claude-plugin/plugin.json", "package.json"]
)
def test_repository_not_shipping_a_channel_manifest_is_accepted(
    conforming_repo, absent_manifest
):
    (conforming_repo / absent_manifest).unlink()

    assert validate.validate_repository(conforming_repo) == []


@pytest.mark.parametrize(
    "unreadable_text", ["{ not json", "[]", '"a string, not an object"']
)
@pytest.mark.parametrize(
    "manifest_path, rule",
    [
        (".claude-plugin/plugin.json", "plugin-manifest-unreadable"),
        ("package.json", "package-manifest-unreadable"),
    ],
)
def test_channel_manifest_that_is_shipped_but_unreadable_is_reported(
    conforming_repo, manifest_path, rule, unreadable_text
):
    (conforming_repo / manifest_path).write_text(unreadable_text)

    assert rules_of(validate.validate_repository(conforming_repo)) == [rule]


def test_unreadable_channel_manifest_violation_names_the_file_without_a_line(
    conforming_repo,
):
    (conforming_repo / "package.json").write_text("{ not json")

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.path, violation.line) == ("package.json", None)


@pytest.mark.parametrize(
    "unusable_version", ["", '"version": "",', '"version": 5,']
)
@pytest.mark.parametrize(
    "manifest_path, rule",
    [
        (".claude-plugin/plugin.json", "version-sync-plugin"),
        ("package.json", "version-sync-package"),
    ],
)
def test_shipped_channel_manifest_naming_no_version_string_is_reported(
    conforming_repo, manifest_path, rule, unusable_version
):
    """A shipped channel must name the released version, not merely not contradict it.

    Were the absent version passed over, deleting the key would be the way to
    silence a disagreement instead of resolving it, and a channel would ship
    under a version nobody declared.
    """
    edit_file(conforming_repo, manifest_path, '"version": "0.1.0",', unusable_version)

    assert rules_of(validate.validate_repository(conforming_repo)) == [rule]


def test_repository_declaring_versions_without_a_canonical_one_is_reported(
    conforming_repo,
):
    """A missing canonical version is drift, because it silences every sync rule.

    The other three rules all compare against the canonical version, so losing
    it while the channels still declare versions would turn the whole guarantee
    off without a word.
    """
    edit_manifest(conforming_repo, '"version": "0.1.0",', "")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "version-sync-canonical"
    ]


PLUGIN_DESCRIPTION = '"description": "Fixture plugin for the validator tests"'


def test_plugin_manifest_description_disagreeing_with_the_marketplace_is_reported(
    conforming_repo,
):
    edit_file(
        conforming_repo,
        ".claude-plugin/plugin.json",
        PLUGIN_DESCRIPTION,
        '"description": "Fixture plugin for the validator tests, reworded"',
    )

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.rule, violation.path) == (
        "description-sync-plugin",
        ".claude-plugin/plugin.json",
    )


@pytest.mark.parametrize(
    "unusable_description",
    ['"description": ""', '"description": "   "', '"description": 5', '"license": "x"'],
)
def test_plugin_manifest_naming_no_description_string_is_reported(
    conforming_repo, unusable_description
):
    edit_file(
        conforming_repo,
        ".claude-plugin/plugin.json",
        PLUGIN_DESCRIPTION,
        unusable_description,
    )

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "description-sync-plugin"
    ]


@pytest.mark.parametrize(
    "unusable_description",
    ['"description": ""', '"description": 5', '"homepage": "x"'],
)
def test_marketplace_plugin_naming_no_description_string_is_reported(
    conforming_repo, unusable_description
):
    edit_file(
        conforming_repo,
        ".claude-plugin/marketplace.json",
        PLUGIN_DESCRIPTION,
        unusable_description,
    )

    violations = validate.validate_repository(conforming_repo)

    assert [(v.rule, v.path) for v in violations] == [
        ("description-sync-plugin", ".claude-plugin/marketplace.json")
    ]


def replace_description(repo, description_line):
    skill_md = repo / "skills" / "ba0918-alpha" / "SKILL.md"
    kept = [
        description_line if line.startswith("description:") else line
        for line in skill_md.read_text().splitlines()
    ]
    skill_md.write_text("\n".join(kept))


@pytest.mark.parametrize(
    "description_line",
    [
        r'description: "Use when the user says \"foo\": bar. 日本語キーワード: 正常系"',
        r'description: "A backslash \\ then a colon: here"',
        "description: 'It''s a rule: details. 日本語キーワード: 正常系'",
    ],
)
def test_quoted_description_with_escaped_interior_quotes_is_accepted(
    conforming_repo, description_line
):
    replace_description(conforming_repo, description_line)

    assert validate.validate_repository(conforming_repo) == []


@pytest.mark.parametrize(
    "description_line",
    [
        'description: "' + 'd' * 1022 + r'\"\""',
        "description: '" + "d" * 1022 + "'''''",
    ],
)
def test_description_length_is_measured_after_unescaping_its_quotes(
    conforming_repo, description_line
):
    replace_description(conforming_repo, description_line)

    assert validate.validate_repository(conforming_repo) == []


@pytest.mark.parametrize(
    "file_link",
    ["[shared](file:///home/someone/notes.md)", "[shared](FILE:///C:/notes.md)"],
)
def test_link_to_a_file_uri_is_reported(conforming_repo, file_link):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(target.read_text() + f"\nSee {file_link}.\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "external-reference"
    ]


def test_reference_definition_to_a_file_uri_is_reported(conforming_repo):
    target = conforming_repo / "skills" / "ba0918-beta" / "SKILL.md"
    target.write_text(target.read_text() + "\n[shared]: file:///home/someone/notes.md\n")

    assert rules_of(validate.validate_repository(conforming_repo)) == [
        "external-reference"
    ]


NOT_UTF8 = "café".encode("latin-1")


@pytest.mark.parametrize("relative_path", ["SKILL.md", "references/notes.md"])
def test_file_in_a_skill_that_is_not_utf8_is_reported_as_unreadable(
    conforming_repo, relative_path
):
    (conforming_repo / "skills" / "ba0918-beta" / relative_path).write_bytes(NOT_UTF8)

    [violation] = validate.validate_repository(conforming_repo)

    assert (violation.rule, violation.path) == (
        "file-unreadable",
        f"skills/ba0918-beta/{relative_path}",
    )


def test_repository_declaring_no_version_anywhere_is_accepted(conforming_repo):
    """A repository that has not released names no version to be checked."""
    edit_manifest(conforming_repo, '"version": "0.1.0",', "")
    edit_file(conforming_repo, ".claude-plugin/plugin.json", '"version": "0.1.0",', "")
    edit_file(conforming_repo, "package.json", '"version": "0.1.0",', "")
    (conforming_repo / "CHANGELOG.md").write_text(
        "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- Nothing released yet.\n"
    )

    assert validate.validate_repository(conforming_repo) == []


