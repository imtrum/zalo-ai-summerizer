
import json

import pytest

from zalo_ai.targets import json_store


def create_store_file(tmp_path, monkeypatch, targets, groups=None):
    """Create a temporary store containing targets and groups."""
    store_file = tmp_path / "targets.json"
    store_file.write_text(
        json.dumps({
            "targets": targets,
            "groups": groups or [],
        }),
        encoding="utf-8",
    )
    monkeypatch.setattr(json_store, "TARGETS_FILE", store_file)


def sample_groups():
    return [
        {
            "id": "study",
            "name": "Study",
            "prompt": "Summarize study conversations.",
        },
        {
            "id": "work",
            "name": "Work",
            "prompt": "Summarize work conversations.",
        },
    ]


def test_load_targets(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics Group",
                "enabled": True,
                "groups": ["study", "work"],
            }
        ],
        groups=sample_groups(),
    )

    targets = json_store.load_targets()

    assert len(targets) == 1
    assert targets[0]["id"] == "conversation_1"
    assert targets[0]["groups"] == ["study", "work"]


def test_load_targets_without_groups(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics Group",
                "enabled": True,
            }
        ],
    )

    targets = json_store.load_targets()

    assert len(targets) == 1
    assert targets[0].get("groups", []) == []


def test_load_targets_rejects_duplicate_ids(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
            },
            {
                "id": "conversation_1",
                "name": "Chemistry",
                "enabled": True,
            },
        ],
    )

    with pytest.raises(ValueError, match="Duplicate target ID"):
        json_store.load_targets()


@pytest.mark.parametrize(
    "groups",
    ["study", [123], None],
)
def test_load_targets_rejects_invalid_groups(
    tmp_path,
    monkeypatch,
    groups,
):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
                "groups": groups,
            }
        ],
    )

    with pytest.raises(ValueError, match="group"):
        json_store.load_targets()


def test_load_targets_rejects_unknown_group_id(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
                "groups": ["unknown"],
            }
        ],
        groups=sample_groups(),
    )

    with pytest.raises(ValueError, match="unknown group ID"):
        json_store.load_targets()


def test_get_enabled_targets(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
            },
            {
                "id": "conversation_2",
                "name": "Chemistry",
                "enabled": False,
            },
        ],
    )

    targets = json_store.get_enabled_targets()

    assert len(targets) == 1
    assert targets[0]["id"] == "conversation_1"


def test_get_enabled_targets_by_group(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
                "groups": ["study"],
            },
            {
                "id": "conversation_2",
                "name": "Work",
                "enabled": True,
                "groups": ["work"],
            },
        ],
        groups=sample_groups(),
    )

    targets = json_store.get_enabled_targets(group_id="study")

    assert len(targets) == 1
    assert targets[0]["id"] == "conversation_1"


def test_add_target(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[],
        groups=sample_groups(),
    )

    json_store.add_target(
        {
            "id": "conversation_1",
            "name": "Physics",
            "enabled": True,
            "groups": ["study"],
        }
    )

    assert json_store.load_targets() == [
        {
            "id": "conversation_1",
            "name": "Physics",
            "enabled": True,
            "groups": ["study"],
        }
    ]


def test_add_existing_target_does_not_duplicate(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
            }
        ],
    )

    json_store.add_target(
        {
            "id": "conversation_1",
            "name": "Physics",
            "enabled": True,
        }
    )

    assert len(json_store.load_targets()) == 1


def test_set_target_enabled(tmp_path, monkeypatch):
    create_store_file(
        tmp_path,
        monkeypatch,
        targets=[
            {
                "id": "conversation_1",
                "name": "Physics",
                "enabled": True,
            }
        ],
    )

    json_store.set_target_enabled("conversation_1", False)

    assert json_store.load_targets() == [
        {
            "id": "conversation_1",
            "name": "Physics",
            "enabled": False,
        }
    ]
