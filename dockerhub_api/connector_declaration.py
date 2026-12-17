"""What Docker Hub provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    ConnectorDeclaration,
    DashboardCard,
)
from scion_sdk.manifest.connector_profile import (
    ConnectorProfile,
    ProfileExample,
    ProfilePurpose,
    ProfileSetting,
)

PROFILE = ConnectorProfile(
    sentence="Browse Docker Hub repositories, tags and image vulnerabilities, and manage organisations, teams and access tokens.",
    asks=(
        "Which tags does my organisation's api repository have, and when was each pushed?",
        "Which known vulnerabilities affect the latest tag of this image?",
        "Who is in my organisation, and which teams can write to this repository?",
    ),
    example=ProfileExample(
        tool="dockerhub_get_repositories",
        arguments={"namespace": "library"},
        text="Lists the public repositories in the namespace; nothing is changed.",
    ),
    purposes=(
        ProfilePurpose(
            purpose="Repositories and tags",
            can_do="List, check and create repositories, read their tags, and set or verify immutable-tag rules.",
            tools=(
                "dockerhub_get_repositor*",
                "dockerhub_check_repository*",
                "dockerhub_create_repository",
                "dockerhub_update_immutable_tags",
                "dockerhub_verify_immutable_tags",
            ),
        ),
        ProfilePurpose(
            purpose="Registry images",
            can_do="Inspect manifests, platforms, digests and referrers, and read, upload or delete blobs and manifests directly in the registry.",
            tools=("dockerhub_registry_*",),
        ),
        ProfilePurpose(
            purpose="Vulnerability scanning",
            can_do="Read CVEs, SBOMs, policy results and summaries for an image, and compare two images.",
            tools=("dockerhub_scout_*",),
        ),
        ProfilePurpose(
            purpose="Organisation members",
            can_do="List, invite, update and remove members, resend or delete invites, export the member list and change organisation settings.",
            tools=(
                "dockerhub_get_org_invites",
                "dockerhub_get_org_members",
                "dockerhub_get_org_settings",
                "dockerhub_export_org_members",
                "dockerhub_bulk_invite",
                "dockerhub_delete_invite",
                "dockerhub_resend_invite",
                "dockerhub_remove_org_member",
                "dockerhub_update_org_member",
                "dockerhub_update_org_settings",
            ),
        ),
        ProfilePurpose(
            purpose="Teams",
            can_do="Create, change and delete teams, manage their members and give a team access to a repository.",
            tools=(
                "dockerhub_*_group",
                "dockerhub_*_groups",
                "dockerhub_*_group_member",
                "dockerhub_get_group_members",
                "dockerhub_assign_repository_group",
            ),
        ),
        ProfilePurpose(
            purpose="Access tokens",
            can_do="List, create, update and delete personal and organisation access tokens.",
            tools=("dockerhub_*_access_token", "dockerhub_*_access_tokens"),
        ),
        ProfilePurpose(
            purpose="Audit logs",
            can_do="Read the audit log and the list of audit actions for an account.",
            tools=("dockerhub_get_audit_*",),
        ),
        ProfilePurpose(
            purpose="Single sign-on provisioning",
            can_do="Read and provision users and schemas through the SCIM interface.",
            tools=("dockerhub_*_scim_*",),
        ),
        ProfilePurpose(
            purpose="Sign-in and status",
            can_do="Log in, complete a two-factor login, mint a short-lived token, and see which identity and rate limit are in use.",
            tools=(
                "dockerhub_login",
                "dockerhub_two_factor_login",
                "dockerhub_create_auth_token",
                "hub_admin_*",
            ),
        ),
        ProfilePurpose(
            purpose="Knowledge graph",
            can_do="Load the repositories of a namespace into the knowledge graph.",
            tools=("dockerhub_ingest_repositories",),
        ),
    ),
    settings=(
        ProfileSetting(
            name="DOCKER_HUB_USER",
            required=False,
            meaning="Your Docker Hub user name; without credentials only public data can be read.",
            example="your-username",
        ),
        ProfileSetting(
            name="DOCKER_HUB_TOKEN",
            required=False,
            meaning="A Docker Hub personal access token used with the user name.",
            example="your-access-token",
        ),
        ProfileSetting(
            name="DOCKERHUB_JWT",
            required=False,
            meaning="A ready-made bearer token, used instead of the user name and token.",
            example="your-jwt",
        ),
        ProfileSetting(
            name="DOCKERHUB_URL",
            required=False,
            meaning="Base URL of the Docker Hub API, only needed to override the default.",
            example="https://hub.docker.com",
        ),
    ),
)

DECLARATION = ConnectorDeclaration.provides_nothing(
    profile=PROFILE,
    title="Docker Hub",
    dashboard=DashboardCard(widget_type="dockerhub", name="Docker Hub", category="DevOps", icon="container", env_prefix="DOCKERHUB"),
)
