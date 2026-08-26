from open_work_memory.models import Observation, WorkItem
from open_work_memory.projection import MarkdownProjector
from open_work_memory.cli import main


def test_projection_is_body_free_and_preserves_manual_notes(tmp_path):
    projector = MarkdownProjector(tmp_path / "vault")
    observations = [
        Observation(
            observed_at="2026-08-26T09:30:00+08:00",
            source="direct",
            state="pending",
            reply_dimensions={"clarity": 4.0},
        )
    ]
    items = [
        WorkItem(
            key="design-review",
            title="Design review",
            people=("Person A",),
            project_key="launch",
            confirmed=True,
        )
    ]

    projector.export_all("2026-08-26", observations, items)
    daily = tmp_path / "vault" / "Daily" / "2026-08-26.md"
    daily.write_text(daily.read_text(encoding="utf-8") + "Keep this manual note.\n", encoding="utf-8")
    projector.export_all("2026-08-26", observations, items)

    assert "Keep this manual note." in daily.read_text(encoding="utf-8")
    assert "chat transcript" in daily.read_text(encoding="utf-8")
    assert (tmp_path / "vault" / "Analysis" / "2026-08-26.md").is_file()
    assert (tmp_path / "vault" / "Trends" / "last-7-days.md").is_file()
    relationships = (tmp_path / "vault" / "Information" / "relationships.md").read_text(encoding="utf-8")
    assert "Design review" in relationships
    assert "Only explicitly confirmed" in relationships


def test_cli_exports_sanitized_json(tmp_path, monkeypatch):
    source = tmp_path / "input.json"
    source.write_text(
        '{"observations": [], "items": []}', encoding="utf-8"
    )
    monkeypatch.setattr(
        "sys.argv",
        [
            "open-work-memory",
            "--input", str(source),
            "--vault", str(tmp_path / "vault"),
            "--day", "2026-08-26",
        ],
    )

    main()

    assert (tmp_path / "vault" / "Daily" / "2026-08-26.md").is_file()
