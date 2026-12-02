import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass
class ProfileManifest:
    handle: str
    name: str
    location: str
    roles: list[str]
    education: str
    links: dict[str, str]
    ecosystems: list[str] = field(default_factory=list)
    featured_projects: list[str] = field(default_factory=list)
    updated_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def __post_init__(self) -> None:
        """Normalize and validate profile fields on initialization."""
        if not self.handle.startswith("@"):
            self.handle = f"@{self.handle.strip()}"

        # Deduplicate roles while preserving order
        self.roles = list(dict.fromkeys(r.strip() for r in self.roles if r.strip()))

        # Ensure all social/portfolio URLs are valid HTTP(S) links
        for platform, url in self.links.items():
            if not url.startswith(("http://", "https://")):
                raise ValueError(f"Invalid URL for '{platform}': {url}")

    def add_link(self, platform: str, url: str) -> None:
        """Safely add or update a profile link with validation."""
        if not url.startswith(("http://", "https://")):
            raise ValueError(f"Invalid URL for '{platform}': {url}")
        self.links[platform.lower()] = url
        self.updated_at = datetime.now(timezone.utc).isoformat()

    def export_json(self, filepath: str | Path = "blacksnow_profile.json") -> Path:
        """Serialize the manifest to JSON using pathlib."""
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(self), indent=4), encoding="utf-8")
        print(f"Exported profile manifest to {path.resolve()}")
        return path

    def export_markdown(self, filepath: str | Path = "PROFILE.md") -> Path:
        """Generate a portable Markdown bio card from the manifest."""
        path = Path(filepath)
        roles_str = " | ".join(self.roles)
        links_md = "\n".join(
            f"- **{platform.title()}**: [{url}]({url})"
            for platform, url in self.links.items()
        )
        projects_md = "\n".join(f"- {proj}" for proj in self.featured_projects)

        content = (
            f"# {self.name} ({self.handle})\n"
            f"**{roles_str}**  \n"
            f"Location: {self.location} | Education: {self.education}\n\n"
            f"## Ecosystems\n{', '.join(self.ecosystems) or 'N/A'}\n\n"
            f"## Featured Projects\n{projects_md or 'N/A'}\n\n"
            f"## Links\n{links_md}\n"
        )
        path.write_text(content, encoding="utf-8")
        print(f"Exported Markdown bio to {path.resolve()}")
        return path

    @classmethod
    def from_json(cls, filepath: str | Path) -> "ProfileManifest":
        """Load an existing profile manifest back into a dataclass instance."""
        data: dict[str, Any] = json.loads(Path(filepath).read_text(encoding="utf-8"))
        return cls(**data)


if __name__ == "__main__":
    profile = ProfileManifest(
        handle="blacksnowmartin",  # Automatically normalized to '@blacksnowmartin'
        name="Martin Kitonga Mwendwa",
        location="Nairobi, Kenya",
        roles=[
            "Blockchain Developer",
            "Network Engineer",
            "Quantitative Research Consultant",
            "EDM Artist & Producer",
        ],
        education="Technical University of Kenya",
        links={
            "github": "https://github.com/blacksnowmartin",
            "facebook": "https://www.facebook.com/martin.mwendwa.3110/",
        },
        ecosystems=["Solana", "ICP", "Arbitrum", "Base", "Stellar"],
        featured_projects=[
            "Worldquant-Brain",
            "SmartLearnChain",
            "CCNP-Entreprise",
            "4DKenya",
            "FundiMzii-App",
        ],
    )

    profile.add_link("linkedin", "https://linkedin.com")
    json_path = profile.export_json()
    profile.export_markdown()

    # Verify round-trip deserialization
    reloaded = ProfileManifest.from_json(json_path)
    assert reloaded.handle == "@blacksnowmartin"
