# Written by a script from the route table of the API. Do not edit.
"""The Jiglink API: one method for each operation of ``/v1``."""

from __future__ import annotations

from typing import Any, Dict, Optional, Union

from ._base import BaseClient, FileInput

VERSION = "0.4.0"


class Client(BaseClient):
    """The Jiglink API: dictionaries in and out; a refusal is a ``JiglinkError`` with its ``code``. A GET, a PUT and
    every POST (it carries one idempotency key) are tried again after a 429 or a 503; nothing else is.

    jiglink = Client(os.environ["JIGLINK_API_KEY"])
    link = jiglink.create_link({"data": {"event": "42"}})
    """

    VERSION = VERSION

    def get_me(
        self,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """What this key is, and may do

        GET /v1/me; needs no scope, any secret key.
        """
        return self._call(
            "GET",
            "/v1/me",
            {},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def list_keys(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """List the keys of the organization

        Of all three kinds, the revoked ones too. Never a secret.

        GET /v1/keys; needs the scope `admin`, an organization's key.

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/keys",
            {},
            query,
            None,
            "json",
        )

    def create_key(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a key

        The secret is in this answer and in no other, except in the answer to the same request repeated with the same
        `Idempotency-Key`.

        POST /v1/keys; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/keys",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
        )

    def revoke_key(
        self,
        key_id: Union[str, int],
        *,
        dry_run: bool = False,
    ) -> None:
        """Revoke a key

        It is refused from now on. A key cannot revoke itself.

        DELETE /v1/keys/{keyId}; needs the scope `admin`, an organization's key.
        """
        self._call(
            "DELETE",
            "/v1/keys/{keyId}",
            {"keyId": key_id},
            None,
            None,
            "none",
            dry_run=dry_run,
        )

    def list_projects(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """List the projects of the organization

        GET /v1/projects; needs the scope `read`, an organization's key.

        query: ``cursor``, ``limit``, ``deleted``.
        """
        return self._call(
            "GET",
            "/v1/projects",
            {},
            query,
            None,
            "json",
        )

    def create_project(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a project

        With both environments, their four domains and an SDK key each.

        POST /v1/projects; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/projects",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
        )

    def get_project(
        self,
        project_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a project

        GET /v1/projects/{projectId}; needs the scope `read`, any secret key.
        """
        return self._call(
            "GET",
            "/v1/projects/{projectId}",
            {"projectId": project_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_project(
        self,
        project_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Change what both environments share

        A changed list of hidden names applies from now on: what is hidden in a link already stays hidden until it is
        set anew. A new `icon` shows on every Bridge page that has the project's icon within a minute, without
        publishing again.

        PATCH /v1/projects/{projectId}; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "PATCH",
            "/v1/projects/{projectId}",
            {"projectId": project_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
        )

    def delete_project(
        self,
        project_id: Union[str, int],
        query: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
    ) -> None:
        """Delete a project

        Its links say that they are no longer active and its keys stop. Its address is never given to anybody else.

        DELETE /v1/projects/{projectId}; needs the scope `admin`, an organization's key.

        query: ``slug``.
        """
        self._call(
            "DELETE",
            "/v1/projects/{projectId}",
            {"projectId": project_id},
            query,
            None,
            "none",
            dry_run=dry_run,
        )

    def get_environment(
        self,
        project_id: Union[str, int],
        environment: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read an environment's settings

        GET /v1/projects/{projectId}/environments/{environment}; needs the scope `read`, any secret key.
        """
        return self._call(
            "GET",
            "/v1/projects/{projectId}/environments/{environment}",
            {"projectId": project_id, "environment": environment},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_environment(
        self,
        project_id: Union[str, int],
        environment: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change an environment's settings

        What is not named stays. Lists are whole lists: with `version`, one that somebody else changed since you read it
        is not replaced (409 `environment.changed`). The addresses are checked against the allowlist as it is after the
        change: while it fills itself (`allowedRedirectDomainsAuto`), it takes their hosts first, in the same write.

        PATCH /v1/projects/{projectId}/environments/{environment}; needs the scope `admin`, any secret key.
        """
        return self._call(
            "PATCH",
            "/v1/projects/{projectId}/environments/{environment}",
            {"projectId": project_id, "environment": environment},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def list_domains(
        self,
        project_id: Union[str, int],
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List a project's domains

        They are made with the project: a default and an alternate one per environment.

        GET /v1/projects/{projectId}/domains; needs the scope `read`, any secret key.

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/projects/{projectId}/domains",
            {"projectId": project_id},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def list_links(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List links

        Every filter narrows; together they must all hold. Archived links are listed unless `archived=false`.

        GET /v1/links; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``, ``q``, ``channel``, ``feature``, ``campaign``, ``tag``, ``folder``, ``createdBy``,
        ``createdAfter``, ``createdBefore``, ``archived``, ``source``, ``ids``, ``externalId``, ``deleted``, ``count``.
        """
        return self._call(
            "GET",
            "/v1/links",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_link(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a link

        POST /v1/links; needs the scope `write`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/links",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_link(
        self,
        link_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a link

        GET /v1/links/{linkId}; needs the scope `read`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "GET",
            "/v1/links/{linkId}",
            {"linkId": link_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_link(
        self,
        link_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change a link

        A merge patch (RFC 7396): what is not named stays, `null` removes. `archived` stops a link and brings it back.

        PATCH /v1/links/{linkId}; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "PATCH",
            "/v1/links/{linkId}",
            {"linkId": link_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def delete_link(
        self,
        link_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a link

        Its paths are never used for another link.

        DELETE /v1/links/{linkId}; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        self._call(
            "DELETE",
            "/v1/links/{linkId}",
            {"linkId": link_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def create_alias(
        self,
        link_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Give a link another path

        The new one is in `url` from now on; the ones before keep leading here. One of its own earlier paths becomes the
        first again.

        POST /v1/links/{linkId}/aliases; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/{linkId}/aliases",
            {"linkId": link_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_organization(
        self,
    ) -> Dict[str, Any]:
        """Read the organization

        The one the key belongs to, or the one a person names.

        GET /v1/organization; needs the scope `read`, an organization's key.
        """
        return self._call(
            "GET",
            "/v1/organization",
            {},
            None,
            None,
            "json",
        )

    def update_organization(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Rename the organization

        Its name, and who gets our notices beside the owners. What is not named stays. A person needs to be an owner or
        an admin.

        PATCH /v1/organization; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "PATCH",
            "/v1/organization",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
        )

    def restore_project(
        self,
        project_id: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Undo the deletion of a project

        Within 30 days of the deletion: its links lead where they did, its keys work again, at the same address. A
        project that is not deleted is answered as it is.

        POST /v1/projects/{projectId}/restore; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/projects/{projectId}/restore",
            {"projectId": project_id},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
        )

    def get_integration(
        self,
        project_id: Union[str, int],
        environment: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check that an app is set up

        Three facts, each with what it was decided on: the association files as the environment's hosts serve them now,
        where a test link leads, and whether an app with the SDK has been seen. Nothing is changed.

        GET /v1/projects/{projectId}/environments/{environment}/integration; needs the scope `read`, any secret key.
        """
        return self._call(
            "GET",
            "/v1/projects/{projectId}/environments/{environment}/integration",
            {"projectId": project_id, "environment": environment},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_sdk_status(
        self,
        project_id: Union[str, int],
        environment: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """See whether an app with the SDK has called

        By platform: how many installs of an app with the SDK this environment has seen, when first and last, and the
        SDK's version. A platform appears within seconds of the first request of an app's first start with the
        environment's SDK key. Cheaper than `getIntegration`, which also reads the association files and asks the Link
        tester. Nothing is changed.

        GET /v1/projects/{projectId}/environments/{environment}/sdk; needs the scope `read`, any secret key.
        """
        return self._call(
            "GET",
            "/v1/projects/{projectId}/environments/{environment}/sdk",
            {"projectId": project_id, "environment": environment},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_link_test(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Ask where a link leads

        For iPhone, Android, a desktop, a crawler and a mail scanner: what the click path answers and why, decided by
        the same rules on the same settings. Nothing is fetched, counted or kept.

        POST /v1/link-tests; needs the scope `read`, any secret key.
        """
        return self._call(
            "POST",
            "/v1/link-tests",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_folders(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's folders

        By name.

        GET /v1/folders; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/folders",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_folder(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a folder

        A name is used once in an environment.

        POST /v1/folders; needs the scope `write`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/folders",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def update_folder(
        self,
        folder_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Rename a folder

        PATCH /v1/folders/{folderId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "PATCH",
            "/v1/folders/{folderId}",
            {"folderId": folder_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def delete_folder(
        self,
        folder_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a folder

        Its links stay, in no folder.

        DELETE /v1/folders/{folderId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/folders/{folderId}",
            {"folderId": folder_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def list_link_templates(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's link templates

        By name.

        GET /v1/link-templates; needs the scope `read`, a project's key (or an organization's with the environment's
        id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/link-templates",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_link_template(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a link template

        Link data with a mark on each field: fixed, default or required. A link names it in `templateId` when it is
        made.

        POST /v1/link-templates; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/link-templates",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_link_template(
        self,
        template_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a link template

        GET /v1/link-templates/{templateId}; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/link-templates/{templateId}",
            {"templateId": template_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_link_template(
        self,
        template_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change a link template

        What is not named stays; `fields` is the whole set. Links made from it before stay as they are.

        PATCH /v1/link-templates/{templateId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "PATCH",
            "/v1/link-templates/{templateId}",
            {"templateId": template_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def delete_link_template(
        self,
        template_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a link template

        Links made from it stay as they are.

        DELETE /v1/link-templates/{templateId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/link-templates/{templateId}",
            {"templateId": template_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def bulk_create_links(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make up to 1 000 links

        An answer per item, in the order sent: each item is checked and made on its own, and one that cannot be is
        refused in its place. Each item counts against the limit of links made. One `Idempotency-Key` stands for the
        whole call. The body is at most 1 MB.

        POST /v1/links/bulk-create; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/bulk-create",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def bulk_update_links(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change up to 1 000 links

        Each item is a merge patch of one link, with its `id`. An answer per item, in the order sent; each item counts
        against the limit of links made. The body is at most 1 MB.

        POST /v1/links/bulk-update; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/bulk-update",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def bulk_archive_links(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Archive up to 1 000 links

        An archived link says that it is no longer active; `updateLink` or `bulkUpdateLinks` bring one back. An answer
        per id, in the order sent.

        POST /v1/links/bulk-archive; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/bulk-archive",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def bulk_delete_links(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Delete up to 1 000 links

        Their paths are never used for another link. An answer per id, in the order sent.

        POST /v1/links/bulk-delete; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/bulk-delete",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def export_links(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """The links as CSV

        The filters of the list, at most 50 000 rows: a larger set is refused, filter it first. A hidden value is never
        in it: `hidden` names it. A cell a spreadsheet would run as a formula starts with `'`. Each data value has a
        column, `data.<name>`; links that have more than 500 names between them get one column `data`, with each link's
        values as JSON. An organization's exports are made one after another.

        GET /v1/links/export; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``q``, ``channel``, ``feature``, ``campaign``, ``tag``, ``folder``, ``createdBy``, ``createdAfter``,
        ``createdBefore``, ``archived``, ``source``, ``ids``, ``externalId``.
        """
        return self._call(
            "GET",
            "/v1/links/export",
            {},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def get_link_qr_code(
        self,
        link_id: Union[str, int],
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """A link's QR code

        PNG or SVG, of the link's `url`.

        GET /v1/links/{linkId}/qr; needs the scope `read`, a project's key (or an organization's with the environment's
        id).

        query: ``format``, ``size``, ``margin``, ``color``, ``background``, ``logo``.
        """
        return self._call(
            "GET",
            "/v1/links/{linkId}/qr",
            {"linkId": link_id},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def get_qr_code(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """A QR code of a long link

        Of an address on one of this environment's own hosts, such as a long link: any other address is refused, not
        drawn.

        GET /v1/qr; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``format``, ``size``, ``margin``, ``color``, ``background``, ``logo``, ``url``.
        """
        return self._call(
            "GET",
            "/v1/qr",
            {},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def export_link_qr_codes(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """The QR codes of many links, as a ZIP

        Of the links that match the filters of the list, at most 1 000: a larger set is refused. One file a link, named
        by its path. Each code counts against the organization’s limit of QR codes.

        GET /v1/links/qr-codes; needs the scope `read`, a project's key (or an organization's with the environment's
        id).

        query: ``format``, ``size``, ``margin``, ``color``, ``background``, ``logo``, ``q``, ``channel``, ``feature``,
        ``campaign``, ``tag``, ``folder``, ``createdBy``, ``createdAfter``, ``createdBefore``, ``archived``, ``source``,
        ``ids``, ``externalId``.
        """
        return self._call(
            "GET",
            "/v1/links/qr-codes",
            {},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def query_analytics(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Count what happened

        Metrics over a period, by hour, day, week or month in a time zone, and one dimension at a time. A filter and
        `group_by` name the same dimension; two dimensions crossed are not asked yet. A bot is in no number but
        `filtered`. Hours are kept 90 days, days two years.

        GET /v1/analytics/query; needs the scope `analytics`, a project's key (or an organization's with the
        environment's id).

        query: ``metrics``, ``from``, ``to``, ``grain``, ``time_zone``, ``group_by``, ``link``, ``platform``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/analytics/query",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def list_events(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List events, newest first

        Taps, first launches, opens and matches as they were written, 90 days back. What is hidden was never written:
        `masked` names it.

        GET /v1/events; needs the scope `analytics`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``, ``kind``, ``platform``, ``link``, ``class``.
        """
        return self._call(
            "GET",
            "/v1/events",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def list_members(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """List the people of the organization

        Everybody with a role in it or a grant on one of its projects, with both. Newest first.

        GET /v1/members; needs the scope `admin`, an organization's key.

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/members",
            {},
            query,
            None,
            "json",
        )

    def update_member(
        self,
        user_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
    ) -> Dict[str, Any]:
        """Change somebody's role, or their grants on single projects

        Never more than the caller has: only an owner gives, changes or takes an owner. The last owner keeps the role.

        PATCH /v1/members/{userId}; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "PATCH",
            "/v1/members/{userId}",
            {"userId": user_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
        )

    def remove_member(
        self,
        user_id: Union[str, int],
        *,
        dry_run: bool = False,
    ) -> None:
        """Remove somebody from the organization

        Their role and every grant on its projects go at once. Only an owner removes an owner; the last owner stays.

        DELETE /v1/members/{userId}; needs the scope `admin`, an organization's key.
        """
        self._call(
            "DELETE",
            "/v1/members/{userId}",
            {"userId": user_id},
            None,
            None,
            "none",
            dry_run=dry_run,
        )

    def list_invitations(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """List the invitations not taken yet

        Pending and expired ones; a taken or withdrawn one is in the audit log.

        GET /v1/invitations; needs the scope `admin`, an organization's key.

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/invitations",
            {},
            query,
            None,
            "json",
        )

    def create_invitation(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Invite somebody by mail

        The mail holds no link that signs in or accepts: the invitation is taken when its address signs in. Limited for
        the organization and for whoever sends.

        POST /v1/invitations; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/invitations",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
        )

    def withdraw_invitation(
        self,
        invitation_id: Union[str, int],
        *,
        dry_run: bool = False,
    ) -> None:
        """Withdraw an invitation

        Signing in as its address takes nothing from now on.

        DELETE /v1/invitations/{invitationId}; needs the scope `admin`, an organization's key.
        """
        self._call(
            "DELETE",
            "/v1/invitations/{invitationId}",
            {"invitationId": invitation_id},
            None,
            None,
            "none",
            dry_run=dry_run,
        )

    def resend_invitation(
        self,
        invitation_id: Union[str, int],
        *,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send an invitation again

        A new mail, and 14 days from now. Limited as a new invitation is.

        POST /v1/invitations/{invitationId}/resend; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/invitations/{invitationId}/resend",
            {"invitationId": invitation_id},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
        )

    def list_audit_log(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Read the audit log of the organization

        Who did what, newest first: people, keys and our own scripts. Never a hidden value. Kept as long as the
        organization.

        GET /v1/audit-log; needs the scope `admin`, an organization's key.

        query: ``cursor``, ``limit``, ``action``, ``actor``, ``project``, ``created_after``, ``created_before``.
        """
        return self._call(
            "GET",
            "/v1/audit-log",
            {},
            query,
            None,
            "json",
        )

    def list_bridge_pages(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the Bridge pages of the project

        Each with its draft, and the version links show. A page is the project's: listed from live or from test, it is
        the same page, and only `defaultFor` (the environment's own default pages) differs.

        GET /v1/bridge-pages; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/bridge-pages",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_bridge_page(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a Bridge page

        As a draft, from a starter page or a document of its own. Nothing is shown until it is published, here with
        `publish: true` (as the dashboard makes a page) or later by `publishBridgePage`. The page is the project's: once
        published, links of both environments show it. Its key is taken in the whole project. A project holds 100 pages
        at most: past that, 409 (`bridge_page.too_many`) until one is deleted.

        POST /v1/bridge-pages; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/bridge-pages",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_bridge_page(
        self,
        page_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a Bridge page

        GET /v1/bridge-pages/{pageId}; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/bridge-pages/{pageId}",
            {"pageId": page_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_bridge_page(
        self,
        page_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Save the draft of a Bridge page, its name or its key

        The draft is never shown, unless `publish` is `true`: then it becomes a new published version in the same call,
        which links show within a minute (how the dashboard saves: it has no drafts). A changed key changes which links
        show the page: `$bridge` names it. A test key may change the draft and the name of any page, but not the key of
        a page a live link can show (`liveCanShow`), nor publish one: 403 `bridge_page.live_key_needed`.

        PATCH /v1/bridge-pages/{pageId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "PATCH",
            "/v1/bridge-pages/{pageId}",
            {"pageId": page_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def delete_bridge_page(
        self,
        page_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a Bridge page

        With its versions, for both environments. Refused while it is a default page of either environment. A link that
        names it shows its environment's default page. A test key may not delete a page a live link can show
        (`liveCanShow`): 403 `bridge_page.live_key_needed`.

        DELETE /v1/bridge-pages/{pageId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/bridge-pages/{pageId}",
            {"pageId": page_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def publish_bridge_page(
        self,
        page_id: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Publish the draft

        It becomes a version that never changes, and links of both environments show it within a minute. A test key may
        publish a page only while no live link can show it (`liveCanShow` is false: never published, and nothing of live
        names it); otherwise 403 `bridge_page.live_key_needed`, and a live key, an organization's key or the dashboard
        publishes it.

        POST /v1/bridge-pages/{pageId}/publish; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/bridge-pages/{pageId}/publish",
            {"pageId": page_id},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_bridge_page_versions(
        self,
        page_id: Union[str, int],
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the published versions of a Bridge page

        Newest first.

        GET /v1/bridge-pages/{pageId}/versions; needs the scope `read`, a project's key (or an organization's with the
        environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/bridge-pages/{pageId}/versions",
            {"pageId": page_id},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_bridge_page_version(
        self,
        page_id: Union[str, int],
        version: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read one published version

        GET /v1/bridge-pages/{pageId}/versions/{version}; needs the scope `read`, a project's key (or an organization's
        with the environment's id).
        """
        return self._call(
            "GET",
            "/v1/bridge-pages/{pageId}/versions/{version}",
            {"pageId": page_id, "version": version},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def restore_bridge_page_version(
        self,
        page_id: Union[str, int],
        version: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Go back to a version

        Links show that version again within a minute, and the draft becomes it. Nothing is deleted: the version that
        was shown stays in the list. A page with versions is published, so a live link can show it: a test key gets 403
        `bridge_page.live_key_needed`.

        POST /v1/bridge-pages/{pageId}/versions/{version}/restore; needs the scope `write`, a project's key (or an
        organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/bridge-pages/{pageId}/versions/{version}/restore",
            {"pageId": page_id, "version": version},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def copy_bridge_page(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make the published version of a page its draft again

        Made for copying a page of test to live while each environment had its own pages. A page is the project's now,
        so the page with the same key is the page itself: its published version becomes its draft (a page never
        published keeps its draft). Kept for the clients that call it; nothing needs it.

        POST /v1/bridge-pages/copy; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/bridge-pages/copy",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def add_ready_bridge_pages(
        self,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add the ready-made Bridge pages

        Makes and publishes each of the pages `standard`, `invitation` and `content` that the project lacks (a page is
        the project's, shown by both environments), and makes `standard` the default page of each platform of the call's
        environment that has none. Calling it again changes nothing, and a page or a default somebody chose is never
        replaced. The dashboard calls it in both environments of a new project; a project made through the API calls it
        itself, once in each environment that should have the defaults.

        POST /v1/bridge-pages/ready; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/bridge-pages/ready",
            {},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_files(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the files of the project

        GET /v1/files; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/files",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def upload_file(
        self,
        file: FileInput,
        *,
        file_name: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Upload a picture, a font or a video

        One file in `multipart/form-data` as `file`, its kind read from its bytes, never from its name or type. A
        picture (PNG, JPEG, WebP, GIF or AVIF, 5 MB and 30 megapixels at most) is written anew as WebP in four widths,
        without what it carried besides the picture; an SVG is never kept. A font is a WOFF2 of 300 KB at most whose
        tables unpack to 4 MB at most, kept as it came. A video is an MP4 (H.264, HEVC, VP9 or AV1) of 20 MB at most and
        4096 pixels a side, kept as it came but for its metadata boxes (`udta`, `meta`: a phone's location among them),
        which are blanked. Each upload gets a new address. An organization's files take 200 MB at most.

        POST /v1/files; needs the scope `write`, a project's key (or an organization's with the environment's id).

        file: a path, or the bytes (then give file_name).
        """
        return self._call(
            "POST",
            "/v1/files",
            {},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
            upload=({}, file, file_name),
        )

    def delete_file(
        self,
        file_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a file

        Refused while a draft or a published page shows it, or while it is the project's icon.

        DELETE /v1/files/{fileId}; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        self._call(
            "DELETE",
            "/v1/files/{fileId}",
            {"fileId": file_id},
            None,
            None,
            "none",
            environment_id=environment_id,
        )

    def list_test_devices(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's test devices

        Newest first, each with whether a reset waits for the device.

        GET /v1/test-devices; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/test-devices",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_test_device(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a test device

        By the install id the SDK gives the app, with a name. An install id is a test device of an environment once.

        POST /v1/test-devices; needs the scope `write`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/test-devices",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def delete_test_device(
        self,
        test_device_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> None:
        """Remove a test device

        A reset that waits for it is dropped too.

        DELETE /v1/test-devices/{testDeviceId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/test-devices/{testDeviceId}",
            {"testDeviceId": test_device_id},
            None,
            None,
            "none",
            environment_id=environment_id,
        )

    def reset_test_device(
        self,
        test_device_id: Union[str, int],
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Reset a test device to a first launch

        The next link that opens the app on the device is answered with `startOver`: the SDK forgets its first launch,
        and the next start counts as a new install, with the same install id. Asked again before then, it is still one
        reset.

        POST /v1/test-devices/{testDeviceId}/reset; needs the scope `write`, a project's key (or an organization's with
        the environment's id).
        """
        return self._call(
            "POST",
            "/v1/test-devices/{testDeviceId}/reset",
            {"testDeviceId": test_device_id},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_webhooks(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's webhook endpoints

        Newest first, ten at most, each with its state, how many deliveries wait and how many clicks were dropped. Never
        a secret.

        GET /v1/webhooks; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/webhooks",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_webhook(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a webhook endpoint

        The address is checked, then a sample of the first type is sent to it at once: an endpoint whose sample is not
        answered with 2xx starts paused (`pausedReason: unverified`) until a sample is. The secret (`whsec_…`) is in
        this answer and in no other, except in the answer to the same request repeated with the same `Idempotency-Key`.
        Ten an environment.

        POST /v1/webhooks; needs the scope `admin`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/webhooks",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_webhook(
        self,
        webhook_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a webhook endpoint

        GET /v1/webhooks/{webhookId}; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/webhooks/{webhookId}",
            {"webhookId": webhook_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def update_webhook(
        self,
        webhook_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change, pause or resume a webhook endpoint

        A merge patch. A new address is checked as a new endpoint's is. Resuming after something waited needs `held`:
        `deliver` sends what waited at 300 a minute, `skip` cancels it (each can still be redelivered). Resuming
        forgives the failures that paused it.

        PATCH /v1/webhooks/{webhookId}; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "PATCH",
            "/v1/webhooks/{webhookId}",
            {"webhookId": webhook_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def delete_webhook(
        self,
        webhook_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Delete a webhook endpoint

        What waited for it is cancelled; its log stays until it is 30 days old.

        DELETE /v1/webhooks/{webhookId}; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/webhooks/{webhookId}",
            {"webhookId": webhook_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def rotate_webhook_secret(
        self,
        webhook_id: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Change a webhook endpoint's secret

        The new secret is in this answer and in no other. For 24 hours every delivery carries two signatures, `v1=` with
        the new secret and `v1=` with the one before, so a receiver can change over without losing one.

        POST /v1/webhooks/{webhookId}/secret; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/webhooks/{webhookId}/secret",
            {"webhookId": webhook_id},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def send_webhook_sample(
        self,
        webhook_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a sample to a webhook endpoint

        A made-up event of one of its types, `sample: true`, signed and sent at once, also to a paused endpoint; the
        answer says what the receiver said. A sample answered with 2xx resumes an endpoint that was never verified.
        Never counted toward a pause. Ten in ten minutes.

        POST /v1/webhooks/{webhookId}/samples; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/webhooks/{webhookId}/samples",
            {"webhookId": webhook_id},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_webhook_deliveries(
        self,
        webhook_id: Union[str, int],
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List a webhook endpoint's deliveries, newest first

        Thirty days of them, samples included. The kept part of an answer is the receiver's text.

        GET /v1/webhooks/{webhookId}/deliveries; needs the scope `read`, a project's key (or an organization's with the
        environment's id).

        query: ``cursor``, ``limit``, ``state``, ``type``.
        """
        return self._call(
            "GET",
            "/v1/webhooks/{webhookId}/deliveries",
            {"webhookId": webhook_id},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_webhook_delivery(
        self,
        webhook_id: Union[str, int],
        delivery_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read one delivery, with its body and every attempt

        GET /v1/webhooks/{webhookId}/deliveries/{deliveryId}; needs the scope `read`, a project's key (or an
        organization's with the environment's id).
        """
        return self._call(
            "GET",
            "/v1/webhooks/{webhookId}/deliveries/{deliveryId}",
            {"webhookId": webhook_id, "deliveryId": delivery_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def redeliver_webhook(
        self,
        webhook_id: Union[str, int],
        delivery_id: Union[str, int],
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a delivery again

        The same bytes with a new signature, once, now; the answer says what the receiver said. Only a delivery that
        finished (succeeded, failed or cancelled) of an endpoint that is not paused. Thirty in ten minutes.

        POST /v1/webhooks/{webhookId}/deliveries/{deliveryId}/redeliver; needs the scope `admin`, a project's key (or an
        organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/webhooks/{webhookId}/deliveries/{deliveryId}/redeliver",
            {"webhookId": webhook_id, "deliveryId": delivery_id},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_webhook_event_types(
        self,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the types of webhook events

        Each with what it means and what its `data` is. The list only grows.

        GET /v1/webhook-event-types; needs no scope, any secret key.
        """
        return self._call(
            "GET",
            "/v1/webhook-event-types",
            {},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def lookup_link(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Find a link by its address, one of its paths, or your own id

        Give exactly one of `url`, `code` and `externalId`. Only this environment is searched: a link of another
        environment or project is not found (404). A deleted link is not found either; `listLinks` with `deleted=true`
        lists those.

        GET /v1/links/lookup; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``url``, ``code``, ``externalId``.
        """
        return self._call(
            "GET",
            "/v1/links/lookup",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def put_link_by_external_id(
        self,
        external_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make or replace the link with your own id

        Makes the link when this environment has none with `externalId`; otherwise makes it what the body says: what is
        given replaces, what is not given is emptied, `data` is replaced whole (hidden values too). The same request
        twice leaves one link as it says, and two at once make one. `alias` and `templateId` are read when the link is
        made; on a later call they must be the link's own or absent (409). Answers 200 either way: a link made by this
        call has `createdAt` equal to `updatedAt`.

        PUT /v1/links/external/{externalId}; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "PUT",
            "/v1/links/external/{externalId}",
            {"externalId": external_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def restore_link(
        self,
        link_id: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Undo the deletion of a link

        Within 30 days of the deletion: the link leads where it did, under all its paths, with its numbers. After that
        it is removed for good (404) and its paths stay taken. A link that is not deleted is answered as it is. Refused
        (409) when another link has taken its `externalId` since.

        POST /v1/links/{linkId}/restore; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/links/{linkId}/restore",
            {"linkId": link_id},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def rotate_key(
        self,
        key_id: Union[str, int],
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Replace a key with a new one

        Makes a key of the same kind, name, scopes, project and end, and answers its secret this once. The replaced key
        keeps working for 24 hours (or until its own end, if sooner), so a backend can switch without a gap, then it is
        refused; revoke it to end it at once. An organization’s or a project’s secret key; an SDK key is public and is
        replaced by making one and revoking the old. A key may rotate itself.

        POST /v1/keys/{keyId}/rotate; needs the scope `admin`, an organization's key.
        """
        return self._call(
            "POST",
            "/v1/keys/{keyId}/rotate",
            {"keyId": key_id},
            None,
            None,
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
        )

    def create_import(
        self,
        fields: Dict[str, str],
        file: FileInput,
        *,
        file_name: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Import links from a file, as a job

        One file in `multipart/form-data` as `file`, after the text fields `action` (and `format`, `dryRun`,
        `templateId`): CSV with a header row, or JSON lines, 50 MB and 1 000 000 rows at most, a line 64 KB and 200
        columns at most. The whole file is read before anything is made: a file over a limit fails with nothing made.
        Then each row goes through the same checks as the single call, once, by a key of its own, so a job that is
        resumed or repeated makes nothing twice; each row counts against the limit of links made, and the job waits
        where a call would be refused. `create` takes the columns of `createLink` (`title`, `alias`, `channel`,
        `feature`, `campaign`, `tags` separated by `;`, `expires_at`, `folder` by name, `data.<name>`); `update`,
        `archive` and `delete` name a link by `id` or `code`. The result has a line for each row refused: its number,
        the field and the reason’s code, never its content. Two jobs of an organization run at once and five more may
        wait; more are refused.

        POST /v1/imports; needs the scope `write`, a project's key (or an organization's with the environment's id).

        fields: sent before the file: ``action``, ``format``, ``dryRun``, ``templateId``.
        file: a path, or the bytes (then give file_name).
        """
        return self._call(
            "POST",
            "/v1/imports",
            {},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
            upload=(fields, file, file_name),
        )

    def create_export(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Export links or events to a file, as a job

        Links by the filters of `listLinks`, with no limit of rows, or the events of a period as `listEvents` gives them
        (needs `analytics` as well), as CSV or JSON lines. A hidden value is in no export. A cell a spreadsheet would
        run as a formula starts with `'`. Five exports an hour an organization; read the file with `getJobResult` when
        the job is `done`.

        POST /v1/exports; needs the scope `read`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/exports",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_jobs(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's imports and exports, newest first

        Each with its state and counts. Jobs of a kind whose scope the key lacks are not listed.

        GET /v1/jobs; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``, ``kind``, ``state``.
        """
        return self._call(
            "GET",
            "/v1/jobs",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_job(
        self,
        job_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a job: its state, counts and result

        Ask again to follow its progress; a webhook of type `job.finished` says when it ends.

        GET /v1/jobs/{jobId}; needs the scope `read`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "GET",
            "/v1/jobs/{jobId}",
            {"jobId": job_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def cancel_job(
        self,
        job_id: Union[str, int],
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Cancel a job

        A job that waits is cancelled at once; one that runs stops at the end of its batch of 500 rows, and its counts
        say how far it came: what was made stays made. A job that has ended is answered as it is.

        POST /v1/jobs/{jobId}/cancel; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/jobs/{jobId}/cancel",
            {"jobId": job_id},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_job_result(
        self,
        job_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """A job's result, as a file

        An export's file; an import's line for each row refused (each row's line for a dry run). Kept seven days. There
        is no address that works without the key.

        GET /v1/jobs/{jobId}/result; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/jobs/{jobId}/result",
            {"jobId": job_id},
            None,
            None,
            "file",
            environment_id=environment_id,
        )

    def create_privacy_request(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Export or erase what is held about one install

        By the install id the SDK gives the app. `export` starts a job (`privacy_export`) whose result holds the
        install's row, its events and whether it is a test device. `erase` removes the install's row, its test device,
        its sealed click payloads and the deliveries that named it, takes its id off its events (they stay as counts, so
        no number changes) and deletes earlier exports of it, at once. 100 an hour an organization.

        POST /v1/privacy-requests; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/privacy-requests",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_privacy_requests(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's privacy requests, newest first

        GET /v1/privacy-requests; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/privacy-requests",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_privacy_request(
        self,
        privacy_request_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a privacy request

        GET /v1/privacy-requests/{privacyRequestId}; needs the scope `admin`, a project's key (or an organization's with
        the environment's id).
        """
        return self._call(
            "GET",
            "/v1/privacy-requests/{privacyRequestId}",
            {"privacyRequestId": privacy_request_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def list_signing_keys(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's signing keys

        Newest first, the revoked ones too. Never a key itself: its `prefix` and its public `keyId`, which a signature
        names.

        GET /v1/signing-keys; needs the scope `admin`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/signing-keys",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_signing_key(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Make a signing key for long links

        The key (`jig_sign_…`) is in this answer and in no other, except in the answer to the same request repeated with
        the same `Idempotency-Key`. A backend signs a link with it as the last parameter, `$sig=v1.<keyId>.<base64url of
        HMAC-SHA256>` (the guide "Signed links"). Every key that is not revoked is valid, so a new one can be made
        beside the old and the old revoked once the backend uses the new. Five not revoked at most. It counts within 60
        seconds.

        POST /v1/signing-keys; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/signing-keys",
            {},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def revoke_signing_key(
        self,
        signing_key_id: Union[str, int],
        *,
        dry_run: bool = False,
        environment_id: Optional[str] = None,
    ) -> None:
        """Revoke a signing key

        A signature made with it is refused from now on (within 60 seconds). Refused (409) for the last key not revoked
        while the environment requires signatures (`signedLinks`): switch that off first, or make another key. A revoked
        key is answered as it is.

        DELETE /v1/signing-keys/{signingKeyId}; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        self._call(
            "DELETE",
            "/v1/signing-keys/{signingKeyId}",
            {"signingKeyId": signing_key_id},
            None,
            None,
            "none",
            dry_run=dry_run,
            environment_id=environment_id,
        )

    def list_custom_domains(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's custom domains

        Newest first, the removed ones too. An environment has one custom domain at most that is not removed.

        GET /v1/custom-domains; needs the scope `read`, a project's key (or an organization's with the environment's
        id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/custom-domains",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def create_custom_domain(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a custom domain

        A subdomain of yours (`go.example.com`) for this environment's links; live and test cannot share one. The answer
        names two DNS records: a TXT record that proves the domain is yours, and a CNAME that brings its traffic here.
        Once the TXT record is seen (checked every minute, or at once by `checkCustomDomain`), the domain's certificate
        is issued as soon as the CNAME points to us; the domain is then `active`, and every link address the api gives
        for this environment uses it (the project's own host keeps working). $5 a month (US, before tax), billed from
        the month after it becomes active. Refused (409) while the environment has one that is not removed, and for a
        domain another project has proven; 503 where custom domains are not offered.

        POST /v1/custom-domains; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "POST",
            "/v1/custom-domains",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_custom_domain(
        self,
        custom_domain_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a custom domain

        Its state, what it waits for, and the DNS records it needs.

        GET /v1/custom-domains/{customDomainId}; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/custom-domains/{customDomainId}",
            {"customDomainId": custom_domain_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def check_custom_domain(
        self,
        custom_domain_id: Union[str, int],
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check a custom domain now

        Asks DNS for the TXT record, and our edge for the hostname and its certificate, at once, instead of within the
        minute, and answers the domain as it then is. A removed domain is answered as it is.

        POST /v1/custom-domains/{customDomainId}/check; needs the scope `admin`, a project's key (or an organization's
        with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/custom-domains/{customDomainId}/check",
            {"customDomainId": custom_domain_id},
            None,
            None,
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def delete_custom_domain(
        self,
        custom_domain_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> None:
        """Remove a custom domain

        Its links stop answering on it at once: the hostname is deleted at our edge, so nobody else can take it over,
        and the addresses the api gives go back to the project's own host. The month it was removed in is still billed
        when it was active at the month's start. Remove the DNS records afterwards. A removed domain is answered as it
        is.

        DELETE /v1/custom-domains/{customDomainId}; needs the scope `admin`, a project's key (or an organization's with
        the environment's id).
        """
        self._call(
            "DELETE",
            "/v1/custom-domains/{customDomainId}",
            {"customDomainId": custom_domain_id},
            None,
            None,
            "none",
            environment_id=environment_id,
        )

    def search_app_store(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Find an app in the App Store

        By its name or its bundle ID, in one country's App Store: each app with its name, seller, bundle ID and App
        Store ID, which an iOS app of `updateEnvironment` takes as `identifier` and `appStoreId`. The Team ID is not in
        the App Store. Jiglink asks Apple's public search and keeps the answer for a few hours; nothing of a project
        changes.

        GET /v1/stores/app-store; needs the scope `read`, any secret key.

        query: ``term``, ``country``.
        """
        return self._call(
            "GET",
            "/v1/stores/app-store",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def check_google_play(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Check that an app is on Google Play

        Whether Google Play has a public page for a package name, and the app's name there. To find an app by its name,
        `searchGooglePlay`. An app only in a closed test has no public page: then choose a testing link for
        `androidStoreUrl`. Nothing of a project changes.

        GET /v1/stores/google-play; needs the scope `read`, any secret key.

        query: ``packageName``.
        """
        return self._call(
            "GET",
            "/v1/stores/google-play",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def search_google_play(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Find an app on Google Play

        By its name or its package name: each app with its name, developer and package name, which an Android app of
        `updateEnvironment` takes as `identifier`. A package name is looked up exactly; a name is searched as Google
        Play's own search page finds it, in English, ten apps at most. Jiglink reads that page and keeps the answer for
        a few hours; when Google Play does not answer or its page cannot be read, `answered` is false: try again, or
        `checkGooglePlay` with the package name. The signing certificate's fingerprint is not on Google Play. Nothing of
        a project changes.

        GET /v1/stores/google-play/search; needs the scope `read`, any secret key.

        query: ``term``.
        """
        return self._call(
            "GET",
            "/v1/stores/google-play/search",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_app_store_icon(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """An app's icon from the App Store

        By the app's App Store ID, in one country's App Store: a WebP of 128 pixels at most, which Jiglink made from the
        icon Apple's own answer named, and keeps for a day. 404 (`store.icon_not_found`) when that App Store has no such
        app or no icon, and (`store.unanswered`) when it did not answer: try again in a minute. Nothing of a project
        changes.

        GET /v1/stores/app-store/icon; needs the scope `read`, any secret key.

        query: ``appStoreId``, ``country``.
        """
        return self._call(
            "GET",
            "/v1/stores/app-store/icon",
            {},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def get_google_play_icon(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> bytes:
        """An app's icon from Google Play

        By the app's package name: a WebP of 128 pixels at most, which Jiglink made from the icon the app's public page
        on Google Play named, and keeps for a day. 404 (`store.icon_not_found`) when Google Play has no public page for
        the package or no icon on it, and (`store.unanswered`) when it did not answer: try again in a minute. Nothing of
        a project changes.

        GET /v1/stores/google-play/icon; needs the scope `read`, any secret key.

        query: ``packageName``.
        """
        return self._call(
            "GET",
            "/v1/stores/google-play/icon",
            {},
            query,
            None,
            "file",
            environment_id=environment_id,
        )

    def get_billing(
        self,
    ) -> Dict[str, Any]:
        """Read the organization's billing

        What the organization's links do because of billing, the card on file (its brand, last four digits and expiry,
        never more), and the month so far: its billable clicks, their price, and the price at that pace by the month's
        end. Every amount is in US cents before tax: the processor, the merchant of record, adds the tax where it
        applies. A card is added, replaced and removed in the dashboard.

        GET /v1/billing; needs the scope `billing`, an organization's key.
        """
        return self._call(
            "GET",
            "/v1/billing",
            {},
            None,
            None,
            "json",
        )

    def update_billing(
        self,
        body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Set the organization's monthly cap and alerts

        The cap and the alert amounts, in US cents before tax; what is not named stays. When the month's clicks cost as
        much as the cap, live links take people to the store or the fallback address until the month ends, without
        Bridge pages, deferred matching or analytics, and the month's clicks are never billed above it; redirects keep
        working. Each alert amount mails the owners and the billing role once a month, and the webhooks `usage.alert`
        and `usage.capped` tell the live environments' endpoints. A person needs to be an owner or have the billing role
        (`403 billing.role`).

        PATCH /v1/billing; needs the scope `billing`, an organization's key.
        """
        return self._call(
            "PATCH",
            "/v1/billing",
            {},
            None,
            body if body is not None else {},
            "json",
        )

    def list_statements(
        self,
        query: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """List the organization's statements

        One a month, newest first, made at 00:00 UTC on the 1st for the month before and charged at 06:00 UTC: the band
        of the month's billable clicks and the amount, with the charge's state and the processor's invoice number.

        GET /v1/billing/statements; needs the scope `billing`, an organization's key.

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/billing/statements",
            {},
            query,
            None,
            "json",
        )

    def get_statement(
        self,
        statement_id: Union[str, int],
    ) -> Dict[str, Any]:
        """Read a statement

        With its lines: the clicks, add-ons, credits and amounts carried.

        GET /v1/billing/statements/{statementId}; needs the scope `billing`, an organization's key.
        """
        return self._call(
            "GET",
            "/v1/billing/statements/{statementId}",
            {"statementId": statement_id},
            None,
            None,
            "json",
        )

    def create_migration(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read what an app has set at another link service

        From Branch, in one of two ways. With one existing link (`source.kind: link`): what its domain says in public
        and where the link leads an iPhone, an Android phone and a computer; needs nothing. With the app's Branch key
        and secret (`source.kind: key`): the app's configuration through Branch's API. Into live there is a third: a
        move already read in the project's test environment (`source.kind: migration`), taken as it was found. The
        answer puts what was found (`found`), what it becomes here (`becomes`) and what the environment has now (`now`)
        side by side, and names what has no equivalent. Nothing of the environment changes until `applyMigration`.
        Jiglink only reads there. The secret is used once and stored nowhere. Ask the person before passing on their
        secret.

        POST /v1/migrations; needs the scope `admin`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "POST",
            "/v1/migrations",
            {},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def list_migrations(
        self,
        query: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List the environment's moves from another service, newest first

        Each with its review against the settings as they are now, and its links.

        GET /v1/migrations; needs the scope `read`, a project's key (or an organization's with the environment's id).

        query: ``cursor``, ``limit``.
        """
        return self._call(
            "GET",
            "/v1/migrations",
            {},
            query,
            None,
            "json",
            environment_id=environment_id,
        )

    def get_migration(
        self,
        migration_id: Union[str, int],
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read a move: the review, what was taken over, its links

        GET /v1/migrations/{migrationId}; needs the scope `read`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "GET",
            "/v1/migrations/{migrationId}",
            {"migrationId": migration_id},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def apply_migration(
        self,
        migration_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        dry_run: bool = False,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Take over what was found into the environment's settings

        Everything that becomes something, or only `items`. It is one `updateEnvironment`, with its checks: an app is
        added beside the ones there are or completes the one with the same identifier, the allowlist grows and loses
        nothing, an address replaces the one in its place. Run again it changes nothing more. Into the environment the
        key or the request is about: choose test first.

        POST /v1/migrations/{migrationId}/apply; needs the scope `admin`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/migrations/{migrationId}/apply",
            {"migrationId": migration_id},
            None,
            body if body is not None else {},
            "json",
            dry_run=dry_run,
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def import_migration_links(
        self,
        migration_id: Union[str, int],
        body: Optional[Dict[str, Any]] = None,
        *,
        idempotency_key: Optional[str] = None,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Move old links, as a job

        Each address of the list is read from Branch with the app's key and made here with the same path and the same
        data names; `externalId` is `branch:<address>`, so a second run updates the link and never makes it twice; a
        link somebody changed here since is left alone (`links.kept`) unless `replaceChanged` is given. Addresses on
        Branch's own domains (`….app.link`) cannot be moved and are only counted (`links.stays`); addresses that carry
        their data themselves need no import (`links.long`). A link whose address leads to a domain that is not on the
        allowlist, or whose path is shorter than 12 characters while it carries a hidden value, is refused as
        `createLink` refuses it. The answer names the job; `getMigration` shows its numbers, `getJobResult` a line for
        each address.

        POST /v1/migrations/{migrationId}/links; needs the scope `write`, a project's key (or an organization's with the
        environment's id).
        """
        return self._call(
            "POST",
            "/v1/migrations/{migrationId}/links",
            {"migrationId": migration_id},
            None,
            body if body is not None else {},
            "json",
            idempotency_key=idempotency_key,
            environment_id=environment_id,
        )

    def get_vendor_lookup(
        self,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Read the lookup of old links on their first tap

        Whether unknown paths on the environment's custom domain are asked for at the service the project moves from,
        until when, how many links that brought, and the last taps it found nothing for. Never the key.

        GET /v1/vendor-lookup; needs the scope `read`, a project's key (or an organization's with the environment's id).
        """
        return self._call(
            "GET",
            "/v1/vendor-lookup",
            {},
            None,
            None,
            "json",
            environment_id=environment_id,
        )

    def put_vendor_lookup(
        self,
        body: Optional[Dict[str, Any]] = None,
        *,
        environment_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Turn on the lookup of old links on their first tap

        For links that were in no list: once the old link domain is this environment's active custom domain, a path
        nobody knows here is asked for once at Branch with the app's key, what Branch has becomes a link here under the
        same path (`source` is `lookup`, `externalId` is `branch:<address>`), and the tap goes on. It is made as
        `importMigrationLinks` makes one, with the same refusals. Whoever tapped waits two seconds at most; after that
        they get "Link not found", and the next tap finds the link. Sent again: a new `key` replaces the one that is
        kept, and without one the lookup goes on with the same key until the new `endsAt`. `422
        vendor_lookup.key_missing` when there is no key to go on with, `422 vendor_lookup.key_refused` when Branch does
        not take it. Ask the person before passing on their key.

        PUT /v1/vendor-lookup; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).
        """
        return self._call(
            "PUT",
            "/v1/vendor-lookup",
            {},
            None,
            body if body is not None else {},
            "json",
            environment_id=environment_id,
        )

    def delete_vendor_lookup(
        self,
        *,
        environment_id: Optional[str] = None,
    ) -> None:
        """Turn off the lookup, and remove its key

        The links it brought stay. A path nobody knows here shows "Link not found" again. Nothing happens when it is
        off.

        DELETE /v1/vendor-lookup; needs the scope `admin`, a project's key (or an organization's with the environment's
        id).
        """
        self._call(
            "DELETE",
            "/v1/vendor-lookup",
            {},
            None,
            None,
            "none",
            environment_id=environment_id,
        )
