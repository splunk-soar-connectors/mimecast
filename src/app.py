# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.


from soar_sdk.app import App

from soar_sdk.params import Param, Params
from pydantic import ConfigDict

from soar_sdk.action_results import ActionOutput, OutputField

from soar_sdk.asset import BaseAsset, AssetField, FieldCategory

from soar_sdk.logging import getLogger


logger = getLogger()


class Asset(BaseAsset):
    base_url: str = AssetField(
        category=FieldCategory.CONNECTIVITY,
        description="Mimecast Base URL e.g. https://api.services.mimecast.com",
        default="https://api.services.mimecast.com",
    )
    client_id: str = AssetField(
        category=FieldCategory.CONNECTIVITY,
        description="Client ID (API 2.0 Application)",
    )
    client_secret: str = AssetField(
        category=FieldCategory.CONNECTIVITY,
        sensitive=True,
        description="Client Secret (API 2.0 Application)",
    )
    verify_server_cert: bool = AssetField(
        category=FieldCategory.CONNECTIVITY,
        description="Verify the TLS certificate presented by the Mimecast server",
        default=True,
    )


app = App(
    name="Mimecast",
    app_type="information",
    logo="logo_mimecast.svg",
    logo_dark="logo_mimecast_dark.svg",
    product_vendor="Mimecast",
    product_name="Mimecast",
    publisher="Splunk",
    appid="ec5c4962-cc77-48bb-89bf-c144a5b4c30f",
    fips_compliant=True,
    encrypt_cache_state=True,
    encrypt_ingest_state=True,
    asset_cls=Asset,
)


class MimecastOutput(ActionOutput):
    """Expose documented fields and preserve additional Mimecast result data."""

    model_config = ConfigDict(extra="allow")


class StatusSummary(ActionOutput):
    status: str


class UrlCountSummary(ActionOutput):
    num_urls: int


class GroupCountSummary(ActionOutput):
    num_groups: int


class MemberCountSummary(ActionOutput):
    num_group_members: int


class EmailCountSummary(ActionOutput):
    num_emails: int


class MetaOutput(ActionOutput):
    status: float = OutputField(cef_types=[], example_values=[200])


class BlocklistUrlParams(Params):
    url: str = Param(description="URL to block", primary=True, cef_types=["url"])
    match_type: str | None = Param(
        description="Set to 'explicit' to block instances of the full URL or set to 'domain' to block any URL with the same domain",  # pragma: allowlist secret
        default="explicit",
        value_list=["explicit", "domain"],
    )
    enable_log_click: bool | None = Param(description="Check to enable click logging")
    comment: str | None = Param(description="Comment to add to the blocked URL")


class BlocklistUrlOutput(MimecastOutput):
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["testxyz.com"]
    )
    scheme: str | None = OutputField(
        column_name="Scheme", cef_types=["url"], example_values=["https"]
    )
    id: str | None = OutputField(
        column_name="Mimecast URL ID",
        cef_types=["mimecast url id"],
        example_values=[
            "wOi3MCwjYFYhZfkYlp2RMAhvN30QSmqOT7D-I9AbwllQ23F4PQVrq-tqZNR_yyCug4NQWyXLVq6ZJ-1zblgUsu_Md3O6Zi0qmGGdl6R5R5s"  # pragma: allowlist secret
        ],
    )
    path: str | None = OutputField(
        column_name="Path", cef_types=[], example_values=["/endpoint"]
    )
    matchType: str | None = OutputField(
        column_name="Match Type", cef_types=[], example_values=["explicit"]
    )
    action: str | None = OutputField(cef_types=[], example_values=["block"])
    comment: str | None = OutputField(
        cef_types=[], example_values=["Blocking explicit match of URL"]
    )
    disableLogClick: bool | None = OutputField(cef_types=[])
    disableRewrite: bool | None = OutputField(cef_types=[])
    disableUserAwareness: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    port: float | None = OutputField(cef_types=[], example_values=[-1])
    queryString: str | None = OutputField(cef_types=[])


class AddMemberParams(Params):
    member: str = Param(
        description="Domain or Email address of a user to add to a group",
        primary=True,
        cef_types=["email", "domain"],
    )
    id: str = Param(
        description="The Mimecast ID of the group to add to",
        primary=True,
        cef_types=["mimecast group id"],
    )


class AddMemberOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Email Added",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    domain: str | None = OutputField(
        column_name="Domain Added", cef_types=["domain"], example_values=["testxyz.com"]
    )
    folderId: str | None = OutputField(
        column_name="Group ID",
        cef_types=["mimecast group id"],
        example_values=[
            "eNoVzr0OgjAUQOF3uasMVv6EjUAQJKBGSWektwZFii1tJMZ3F_eTL-cDClstsWMQAn8VZo3lUNValXI7Z7f7PuVekuZ5Qd-7hGozy3jcHFe13UwZOcT0lPuP7mIix3XpFSzoWTNCyJteoQWtVpN4omwFw4WPz1VCIj9wgiU0KFUnBgiJBVz0DOV_wfFt4n1_fKEv7A"  # pragma: allowlist secret
        ],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNoVzU8LgjAYgPHvsqtCzRait5qp_bOYiB06OV9jaXth08ii756dH_g9H2JBDgZUTUKSDMn9OhPHG-ydU2nSg-zbBRN66WT0jPNs9Ksuj_xdUarte8QXbwRu-EXE65TyysaauEQOtscHGIk1TCTPs4iu_IAFU3uCsQo1CalLGuxqMJ3S7X_tBR5j3x_CFS1J"  # pragma: allowlist secret
        ],
    )
    internal: bool | None = OutputField(cef_types=[])


class RemoveMemberParams(Params):
    member: str = Param(
        description="Domain or Email address of a user to remove from the group",
        primary=True,
        cef_types=["email", "domain"],
    )
    id: str = Param(
        description="Mimecast group ID to remove from",
        primary=True,
        cef_types=["mimecast group id"],
    )


class RemoveMemberOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Email Removed",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    domain: str | None = OutputField(
        column_name="Domain Removed",
        cef_types=["domain"],
        example_values=["testxyz.com"],
    )
    folderId: str | None = OutputField(
        column_name="Group ID",
        cef_types=["mimecast group id"],
        example_values=[
            "eNoVzr0OgjAUQOF3uasMVv6EjUAQJKBGSWektwZFii1tJMZ3F_eTL-cDClstsWMQAn8VZo3lUNValXI7Z7f7PuVekuZ5Qd-7hGozy3jcHFe13UwZOcT0lPuP7mIix3XpFSzoWTNCyJteoQWtVpN4omwFw4WPz1VCIj9wgiU0KFUnBgiJBVz0DOV_wfFt4n1_fKEv7A"  # pragma: allowlist secret
        ],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNoVzU8LgjAYgPHvsqtCzRait5qp_bOYiB06OV9jaXth08ii756dH_g9H2JBDgZUTUKSDMn9OhPHG-ydU2nSg-zbBRN66WT0jPNs9Ksuj_xdUarte8QXbwRu-EXE65TyysaauEQOtscHGIk1TCTPs4iu_IAFU3uCsQo1CalLGuxqMJ3S7X_tBR5j3x_CFS1J"  # pragma: allowlist secret
        ],
    )
    internal: bool | None = OutputField(cef_types=[])


class BlocklistSenderParams(Params):
    sender: str = Param(
        description="The email address of the sender to block",
        primary=True,
        cef_types=["email"],
    )
    to: str = Param(
        description="The email address of the recipient",
        primary=True,
        cef_types=["email"],
    )


class BlocklistSenderOutput(MimecastOutput):
    sender: str | None = OutputField(
        column_name="Blocked Sender",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    to: str | None = OutputField(
        column_name="Recipient",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "MTOKEN:eNoVzU0LgjAcgPHv8r8myNQlelNHOYRMLNbBi7odRjhjb_RC3z07P_B7PmDE7LSQHHJo_PKueyTNEKqOtzdcl2Vih3BPDpQ27HkkzPmXrh7ReXeNR1ujtmIdTe_y4osEYzZBALMzdl2EnlcuNrPqTwQVaZZkW_NCG7kqyFEAy6iMUPw_jlCMvz8iLiut"  # pragma: allowlist secret
        ],
    )
    meta: MetaOutput | None
    type: str | None = OutputField(cef_types=[], example_values=["Block"])


class AllowlistSenderParams(Params):
    sender: str = Param(
        description="The email address of the sender to allow",
        primary=True,
        cef_types=["email"],
    )
    to: str = Param(
        description="The email address of the recipient",
        primary=True,
        cef_types=["email"],
    )


class AllowlistSenderOutput(MimecastOutput):
    sender: str | None = OutputField(
        column_name="Permitted Sender",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    to: str | None = OutputField(
        column_name="Recipient",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "MTOKEN:eNqrVipOTS4tSs1MUbJSsixNyonyDYtINTKqTMvzKQjwyo3MKTNzcfP09A6vcHcJLy2rLHIuMArQDjVOLPEw9HcOD_Q0z84MKXM0MTUNT1LSUUouLS7Jz00tSs5PSQWa6Bzs52LoaG5pYgmUK0stKs7Mz1OyMtRRyk3MK07NSwFZa2RobFYLAA6zK7o"  # pragma: allowlist secret
        ],
    )
    type: str | None = OutputField(cef_types=[], example_values=["Permit"])


class AllowlistUrlParams(Params):
    url: str = Param(description="URL to allow", primary=True, cef_types=["url"])
    match_type: str | None = Param(
        description="Set to 'explicit' to permit instances of the full URL or set to 'domain' to permit any URL with the same domain",  # pragma: allowlist secret
        default="explicit",
        value_list=["explicit", "domain"],
    )
    enable_log_click: bool | None = Param(description="Check to disable click logging")
    comment: str | None = Param(description="Comment to add to the allowed URL")
    enable_rewrite: bool | None = Param(description="Check to disable domain rewrite")
    enable_user_awareness: bool | None = Param(
        description="Check to disable user awareness"
    )


class AllowlistUrlOutput(MimecastOutput):
    scheme: str | None = OutputField(
        column_name="Scheme", cef_types=["url"], example_values=["https"]
    )
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["testxyz.com"]
    )
    path: str | None = OutputField(
        column_name="Path", cef_types=[], example_values=["/endpoint"]
    )
    matchType: str | None = OutputField(
        column_name="Match Type", cef_types=[], example_values=["domain"]
    )
    id: str | None = OutputField(
        column_name="Mimecast URL ID",
        cef_types=["mimecast url id"],
        example_values=[
            "wOi3MCwjYFYhZfkYlp2RMAhvN30QSmqOT7D-I9AbwllQ23F4PQVrq-tqZNR_yyCuWPB8PV2NjF7ke71Hkwf_xMpMzeaandNiXD7S8f32F9M"  # pragma: allowlist secret
        ],
    )
    action: str | None = OutputField(cef_types=[], example_values=["permit"])
    comment: str | None = OutputField(
        cef_types=[], example_values=["Added testxyz.com to the allowlist"]
    )
    disableLogClick: bool | None = OutputField(cef_types=[])
    disableRewrite: bool | None = OutputField(cef_types=[])
    disableUserAwareness: bool | None = OutputField(cef_types=[])
    port: float | None = OutputField(cef_types=[], example_values=[-1])
    queryString: str | None = OutputField(cef_types=[])


class UnblocklistUrlParams(Params):
    id: str = Param(
        description="URL ID to unblock",
        column_name="Mimecast URL ID",
        primary=True,
        cef_types=["mimecast url id"],
    )


class UnblocklistUrlDataOutput(MimecastOutput):
    id: str = OutputField(cef_types=["mimecast url id"])


class UnblocklistUrlOutput(MimecastOutput):
    data: list[UnblocklistUrlDataOutput] | None
    meta: MetaOutput | None


class UnallowlistUrlOutput(MimecastOutput):
    data: list[UnblocklistUrlDataOutput] | None
    meta: MetaOutput | None


class UnallowlistUrlParams(Params):
    id: str = Param(
        description="URL ID to remove from the allowlist",
        column_name="Mimecast URL ID",
        primary=True,
        cef_types=["mimecast url id"],
    )


class ListUrlsParams(Params):
    max_results: float | None = Param(description="Max results to return")


class ListUrlsOutput(MimecastOutput):
    action: str | None = OutputField(
        column_name="Action", cef_types=[], example_values=["block"]
    )
    scheme: str | None = OutputField(
        column_name="Scheme", cef_types=["url"], example_values=["https"]
    )
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["www.test.xyz"]
    )
    path: str | None = OutputField(
        column_name="Path", cef_types=[], example_values=["/log"]
    )
    matchType: str | None = OutputField(
        column_name="Match Type", cef_types=[], example_values=["explicit"]
    )
    id: str | None = OutputField(
        column_name="Mimecast URL ID", cef_types=["mimecast url id"]
    )
    comment: str | None = OutputField(cef_types=[], example_values=["test comment"])
    disableLogClick: bool | None = OutputField(cef_types=[])
    disableRewrite: bool | None = OutputField(cef_types=[])
    disableUserAwareness: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    port: float | None = OutputField(cef_types=[], example_values=[-1])
    queryString: str | None = OutputField(cef_types=[])


class ListGroupsParams(Params):
    page_size: float | None = Param(description="Number of results to request")
    query: str | None = Param(description="A string to query for")
    source: str | None = Param(
        description="A group source to filter on, either 'cloud' or 'ldap'"
    )


class FoldersOutput(MimecastOutput):
    description: str | None = OutputField(
        column_name="Group", cef_types=[], example_values=["Relay", "Permitted senders"]
    )
    userCount: float | None = OutputField(
        column_name="Member Count", cef_types=[], example_values=[4]
    )
    id: str | None = OutputField(
        column_name="Group ID",
        cef_types=["mimecast group id"],
        example_values=[
            "eNoVzkELgjAYgOH_8l3zsnSJ3sakkiKNitHRtm8wnE02HUX037P7y8P7gYBy9mgUlBDug2j5sW9SJunAgiGxsHpTbev6IF67Sszx7fm4ble3tJv2pOHiXOe9uUaWUSoekIBV3Qil7mzABOQcJjegl07hwvPLqSIsL7JiCSP6YNwTSpKAdlah_y9keUro9wc8pS9q"  # pragma: allowlist secret
        ],
    )
    folderCount: float | None = OutputField(cef_types=[], example_values=[0])
    parentId: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNoVzs0KgkAUQOF3udsEm_xDd6JYEphSOi3c2MyVJHN0Rocievdsf-A7H1DIFokdhwBIbeZ3l3pZNVwTWVSTnlhp1aYbJ2l6pK99TBf9ltG4yzel1cwHcopokXqP7qJD23HoDQzoeTNC0Da9QgPYombxRMkExxWIzllMQs-3_TXUKFUnBgiIAa3oOcr_xPb7A7sYLvQ"  # pragma: allowlist secret
        ],
    )
    source: str | None = OutputField(cef_types=[], example_values=["cloud"])


class GroupsOutput(MimecastOutput):
    folders: list[FoldersOutput] | None
    query: str | None = OutputField(cef_types=[], example_values=["Senders"])
    source: str | None = OutputField(cef_types=[], example_values=["cloud"])


class PaginationOutput(MimecastOutput):
    next: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNodjskOgjAURf-lW1lYNELdiagxTBKGyBLbpykBazpoivHfJSxvTnLO_aJX-wDFR-AMbbGDFFAj54GazJZ5b7tPvApCWnrZZrCdv6zy5Hw8XMDkN5u4VS36gvAAk3vtRuoU--loIrJovCtyEDVKiwEkFQwm475IQ7zzyJpM7A1ScfGcqxKokEzpVur5x-8P9e4xgQ"  # pragma: allowlist secret
        ],
    )
    pageSize: float | None = OutputField(cef_types=[], example_values=[1])
    previous: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNodjc0KgkAYAN9lrwm5Jth2q6wof1BEsehi66dslhv7uUVG7555HAZmPuRR1ICiB1GSBTUIAtdqBBJRv07dJj80p1l7ntrNtcJXi2YaB_vtJgIdX96BlWbyljCxoqzKLA93_jzstccmRycnBuEaO3kHxWUJQ3KdhC5dOsxmg3uCQiHbcauAS1ViV6ju_za_PzBDMfk"  # pragma: allowlist secret
        ],
    )
    totalCount: float | None = OutputField(cef_types=[], example_values=[3])


class PaginatedMetaOutput(MimecastOutput):
    pagination: PaginationOutput | None
    status: float | None = OutputField(cef_types=[], example_values=[200])


class ListGroupsOutput(MimecastOutput):
    groups: list[GroupsOutput] | None
    meta: PaginatedMetaOutput | None


class ListMembersParams(Params):
    page_size: float | None = Param(description="Number of results to request")
    id: str = Param(
        description="Mimecast ID of the group to return",
        primary=True,
        cef_types=["mimecast group id"],
    )


class GroupmembersOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Email Address",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    domain: str | None = OutputField(
        column_name="Domain", cef_types=["domain"], example_values=["testxyz.com"]
    )
    internal: bool | None = OutputField(cef_types=[])
    name: str | None = OutputField(cef_types=[])
    type: str | None = OutputField(cef_types=[], example_values=["created_manually"])


class MembersOutput(MimecastOutput):
    groupMembers: list[GroupmembersOutput] | None


class ListMembersOutput(MimecastOutput):
    members: list[MembersOutput] | None
    meta: PaginatedMetaOutput | None


class FindMemberParams(Params):
    member: str = Param(
        description="The member to find",
        primary=True,
        cef_types=["email", "domain"],
        column_name="Member",
    )
    type: str = Param(
        description="The domain or email of the member to find",
        default="email",
        value_list=["email", "domain"],
    )
    id: str = Param(
        description="The Mimecast ID of the group to search",
        column_name="Mimecast Group ID",
        primary=True,
        cef_types=["mimecast group id"],
    )


class FindMemberOutput(MimecastOutput):
    type: str | None = OutputField(cef_types=[], example_values=["created_manually"])
    member: str | None = OutputField(cef_types=["email", "domain"])
    id: str | None
    domain: str | None = OutputField(
        cef_types=["domain"], example_values=["testxyz.com"]
    )
    emailAddress: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    internal: bool | None = OutputField(cef_types=[])
    meta: MetaOutput | None
    name: str | None = OutputField(cef_types=[])


class RunQueryParams(Params):
    model_config = ConfigDict(populate_by_name=True, serialize_by_alias=True)

    start: str | None = Param(
        description="YYYY-MM-DDTHH:MM:SS+0000 (Date and time of the earliest email to track)"  # pragma: allowlist secret
    )
    end: str | None = Param(
        description="YYYY-MM-DDTHH:MM:SS+0000 (Date and time of the latest email to track)"  # pragma: allowlist secret
    )
    search_reason: str | None = Param(description="Reason for tracking an email")
    message_id: str | None = Param(
        description="The Internet message ID of the message to track"
    )
    sender_ip: str | None = Param(
        description="Source IP address of an email to track",
        primary=True,
        cef_types=["ip"],
    )
    subject: str | None = Param(description="The subject of an email to track")
    from_: str | None = Param(
        description="Sending email address or domain of the emails to track",
        primary=True,
        cef_types=["email", "domain"],
        alias="from",
    )
    to: str | None = Param(
        description="Recipient email address or domain of the emails to track",
        primary=True,
        cef_types=["email", "domain"],
    )


class FromenvOutput(MimecastOutput):
    displayableName: str | None = OutputField(
        cef_types=["email"], example_values=["Domain postMaster address"]
    )
    emailAddress: str | None = OutputField(
        column_name="Sender", cef_types=["email"], example_values=["test@testxyz.com"]
    )


class FromhdrOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    displayableName: str | None = OutputField(
        cef_types=["email"], example_values=["Domain postMaster address"]
    )


class ToOutput(MimecastOutput):
    emailAddress: str | None = OutputField(
        column_name="Recipient",
        cef_types=["email"],
        example_values=["test@testxyz.com"],
    )
    displayableName: str | None = OutputField(
        cef_types=[], example_values=["Test name"]
    )


class RunQueryOutput(MimecastOutput):
    status: str | None = OutputField(cef_types=[], example_values=["held", "archived"])
    fromHdr: FromhdrOutput | None
    senderIP: str | None = OutputField(
        column_name="Sender IP", cef_types=["ip"], example_values=["8.8.8.8"]
    )
    to: list[ToOutput] | None
    id: str | None = OutputField(
        column_name="Email ID",
        cef_types=["mimecast email id"],
        example_values=[
            "eNpFjttKw0AURf9lXm2w00xmmiJCSawNhWpJZF6EMJeDBk1S56ZF_HcnFenr2Wevtb-RBeUNdBqt0FJuP3izf762_tO5bkc3de3uAi03VbXjX_cl9-FkiuPi8eopFW6LHwp-qNhb14Q1yTIu0Qz1YK14gdoJ521zOkLkvsK7vkQHDx6q6GM0wzPk-mFy20E7MD2Of8pbN_Zg1KindlHvS7xmOcljJpTrwt_ay72dSO0_oZ3PcXsjMZapojohAlRClhInIheQZCxli5RQTXJ8G4EBjO3GAa2mKcNZGPvo5xc8XFcV"  # pragma: allowlist secret
        ],
    )
    attachments: bool | None = OutputField(cef_types=[])
    detectionLevel: str | None = OutputField(cef_types=[], example_values=["relaxed"])
    fromEnv: FromenvOutput | None
    info: str | None = OutputField(
        column_name="Email Status",
        cef_types=[],
        example_values=[
            "Message Hold Applied - Spam Signature policy",
            "Indexed and archived",
        ],
    )
    meta: MetaOutput | None
    received: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    route: str | None = OutputField(cef_types=[], example_values=["inbound"])
    sent: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    spamScore: float | None = OutputField(cef_types=[], example_values=[0])
    subject: str | None = OutputField(
        cef_types=[], example_values=["Delivery Status Notification (Delay)"]
    )


class GetEmailParams(Params):
    id: str = Param(
        description="The Mimecast ID of the email to load",
        primary=True,
        cef_types=["mimecast email id"],
    )


class ComponentsOutput(MimecastOutput):
    extension: str | None = OutputField(cef_types=[], example_values=["eml"])
    hash: str | None = OutputField(
        cef_types=["sha256"],
        example_values=[
            "2a6ad7bb022e15084dcc49a028814ca8ca291e8b3f17c9fc632225d51d6268bc"  # pragma: allowlist secret
        ],
    )
    mimeType: str | None = OutputField(
        cef_types=[], example_values=["message/rfc822-stubbed"]
    )
    name: str | None = OutputField(cef_types=[], example_values=["transmission.eml"])
    size: float | None = OutputField(cef_types=[], example_values=[2683])
    type: str | None = OutputField(
        cef_types=[], example_values=["Email Transmission File"]
    )


class MessageinfoOutput(MimecastOutput):
    # Keep the vendor's recipient value as-is, including string and array forms.
    contentExpiration: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DD HH:MM:SS (22 Days)"]
    )
    fromEnvelope: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.net"]
    )
    fromHeader: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.net"]
    )
    metadataExpiration: str | None = OutputField(
        cef_types=[], example_values=["Message Expired"]
    )
    processed: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    route: str | None = OutputField(cef_types=[], example_values=["inbound"])
    sent: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    subject: str | None = OutputField(
        cef_types=[], example_values=["Delivery Status Notification (Delay)"]
    )
    transmissionInfo: str | None = OutputField(
        cef_types=[],
        example_values=[
            "<pre>\nReceived: from mail-qk1-f200.testxyz.com (mail-qk1-f200.testxyz.com\r\n [209.85.222.200]) (Using TLS) by sandbox-smtp-1.mimecast.com with ESMTP id\r\n snd-mta-1-_OTU2hbdN9SvNqWmj6CtyQ-1; Mon, 22 Oct 2018 01:49:54 +0100\r\nReceived: by mail-qk1-f200.testxyz.com with SMTP id z10-v6so2949811qkl.4\r\n        for &lt;test@testxyz.com&gt;; Sun, 21 Oct 2018 17:49:52 -0700 (PDT)\r\nDKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed;\r\n        d=testmail.com; s=20161025;\r\n        h=from:to:auto-submitted:subject:references:in-reply-to:message-id\r\n         :date;\r\n        bh=p40BSvGAbUMaz+8RbOAWepKiod/tLGkEO2PHzoEM+wg=;\r\n        b=Iwa94go0/fyCIBtyMA6eT/xwwafTNo7oAqN3Gzd/mQ+tgVvvjV86dA7qk6+PoK5UvT\r\n         bgXhPGwO9mgnTlus964g1RM7zZR+lUqPwiNu+dCLbgLj7wnLySac9Mruf+uVWK2yjVCL\r\n         n7v98IPUwJ8YM3KtZ1EyVfgId6tV+mAOHLyI6r+tjsuBw49ixe/ciFpgC16lqQQgnv1k\r\n         yFQmqcpoTjgey087FBJlhJOS4yloApQVOSoOCZu3vFIOL7+HWk5FA1DrhwJMX3GS+cNa\r\n         cHDizNKcT53ahriflehD0v+PTUU5t1tp+v/u4+WSa81iUJuVWy12Ju8OiZevhKTNXrLQ\r\n         bDOw==\r\nX-Test-DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed;\r\n        d=1e100.net; s=20161025;\r\n        h=x-gm-message-state:from:to:auto-submitted:subject:references\r\n         :in-reply-to:message-id:date;\r\n        bh=p40BSvGAbUMaz+8RbOAWepKiod/tLGkEO2PHzoEM+wg=;\r\n        b=dsAAYj6j8l4bbG1ZOIZ0oqeP4w78tKLJgmsR114mnDO86vcDrXtbQBzJus2RgnNuaU\r\n         LIdblClCd7/KVqWRmAUexmBJJQUPQxei9xzC3viaUC8SmMpxR3IRgW5t8h1mIh8US5rN\r\n         BJRbwFkJXW69axPls4hcaVjJX1Bv5ZEoCDzKr5vHyZSM1LSStPgVch9fOK5L0Mslk0kG\r\n         uBT1j79veDZ/aurcu3hEQf3wdJL45dEfLmQ9upzR2PYuGeZMpXJe7ixOW1kAkUJydnks\r\n         AaRhnxsVhg2Zftgryk1J1CNoIYstYkB8W29TReYe9qZpVbuKnihqW2q1QYxj8ZJKuoR6\r\n         jh0g==\r\nX-Gm-Message-State: AGRZ1gKQJRyOODxqNWjJ7eyJKDNjsu+vILI262v6Ghnb0hPs+rGqUC8j\r\n\tlig7e5AcpOUJjW9AIBmLJ1YtZMoC6qYobE8c8/d+\r\nX-Test-Smtp-Source: AJdET5dsv29R3SoxJaGOxYHLcgoSXVYBLrB+2RIbX+JXkwDALJAf7uzyX6lD5BJ8GRKADLISq4ht6l++3JW+zrR1MHi4cHzwupFCKw==\r\nX-Received: by 2002:ac8:76d9:: with SMTP id q25-v6mr12277558qtr.35.1540169390891;\r\n        Sun, 21 Oct 2018 17:49:50 -0700 (PDT)\r\nReturn-Path: &lt;&gt;\r\nReceived: by 2002:ac8:76d9:: with SMTP id q25-v6mr12859955qtr.35; Sun, 21 Oct\r\n 2018 17:49:50 -0700 (PDT)\r\nFrom: Mail Delivery Subsystem &lt;mailer-daemon@testmail.com&gt;\r\nTo: test@testxyz.com\r\nAuto-Submitted: auto-replied\r\nSubject: Delivery Status Notification (Delay)\r\nReferences: &lt;CAE0897Aqtq2HaSRyLNGTn=QBgKhR5Tuc+QsHt_F1WcGfmpYGgQ@mail.testxyz.com&gt;\r\nIn-Reply-To: &lt;CAE0897Aqtq2HaSRyLNGTn=QBgKhR5Tuc+QsHt_F1WcGfmpYGgQ@mail.testxyz.com&gt;\r\nMessage-ID: &lt;5bcd1eae.1c69fb81.d67aa.b4d0.GMR@mx.testxyz.com&gt;\r\nDate: Sun, 21 Oct 2018 17:49:50 -0700 (PDT)\r\nX-MC-Unique: _OTU2hbdN9SvNqWmj6CtyQ-1\r\nContent-Type: multipart/report; boundary=&quot;0000000000007011f50578c6a1a3&quot;; report-type=delivery-status\r\n\r\n--0000000000007011f50578c6a1a3\r\nContent-Type: multipart/related; boundary=&quot;000000000000701f470578c6a1a9&quot;\r\n\r\n--000000000000701f470578c6a1a9\r\nContent-Type: multipart/alternative; boundary=&quot;000000000000701f540578c6a1aa&quot;\r\n\r\n--000000000000701f540578c6a1aa\r\nContent-Type: text/plain; charset=&quot;UTF-8&quot;\r\nX-Mimecast-Att: mailfile=&quot;11810220149550021&quot;;\r\n\r\n\r\n--000000000000701f540578c6a1aa\r\nContent-Type: text/html; charset=&quot;UTF-8&quot;\r\nX-Mimecast-Att: mailfile=&quot;11810220149550041&quot;;\r\n\r\n\r\n--000000000000701f540578c6a1aa--\r\n\r\n--000000000000701f470578c6a1a9\r\nContent-Type: image/png; name=&quot;icon.png&quot;\r\nContent-Disposition: attachment; filename=&quot;icon.png&quot;\r\nContent-Transfer-Encoding: base64\r\nContent-ID: &lt;icon.png&gt;\r\nX-Mimecast-Att: mailfile=&quot;11810220149550061&quot;;\r\n\r\n\r\n--000000000000701f470578c6a1a9\r\nContent-Type: image/png; name=&quot;warning_triangle.png&quot;\r\nContent-Disposition: attachment; filename=&quot;warning_triangle.png&quot;\r\nContent-Transfer-Encoding: base64\r\nContent-ID: &lt;warning_triangle.png&gt;\r\nX-Mimecast-Att: mailfile=&quot;11810220149550081&quot;;\r\n\r\n\r\n--000000000000701f470578c6a1a9--\r\n\r\n--0000000000007011f50578c6a1a3\r\nContent-Type: message/delivery-status\r\nX-Mimecast-Att: mailfile=&quot;11810220149550101&quot;;\r\n\r\n\r\n--0000000000007011f50578c6a1a3\r\nContent-Type: message/rfc822\r\nX-Mimecast-Att: mailfile=&quot;11810220149550161&quot;;\r\n\r\n\r\n--0000000000007011f50578c6a1a3--\r\n\n</pre>"  # pragma: allowlist secret
        ],
    )


class TransmissioncomponentsOutput(MimecastOutput):
    fileName: str | None = OutputField(cef_types=[], example_values=["bodypart.eml"])
    fileType: str | None = OutputField(cef_types=[], example_values=["Email Body Part"])
    hash: str | None = OutputField(
        cef_types=["sha256"],
        example_values=[
            "297d84edb4d1a004121f3c427a0066c7a10412dc21e3724482af323877d07a53"  # pragma: allowlist secret
        ],
    )
    txSize: float | None = OutputField(cef_types=[], example_values=[570])


class TxinfoOutput(MimecastOutput):
    actualSize: float | None = OutputField(cef_types=[], example_values=[14468])
    compressedStoreSize: float | None = OutputField(
        cef_types=[], example_values=[11005]
    )
    deliveryType: str | None = OutputField(
        cef_types=[], example_values=["Encrypted (TLS)"]
    )
    processEndTime: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    processStartTime: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    processingServer: str | None = OutputField(
        cef_types=[], example_values=["snd-mta-1.snd.mimecast.lan"]
    )
    queueDetailStatus: str | None = OutputField(
        cef_types=[], example_values=["Message Hold Applied - Spam Signature policy"]
    )
    receiptAck: str | None = OutputField(
        cef_types=[],
        example_values=[
            "250 SmtpThread-245773-1540169396482@snd-mta-1.snd.mimecast.lan Received OK"  # pragma: allowlist secret
        ],
    )
    remoteIp: str | None = OutputField(cef_types=["ip"], example_values=["8.8.8.8"])
    remoteServer: str | None = OutputField(
        cef_types=[], example_values=["mail-qk1-f200.testxyz.com"]
    )
    remoteServerGreeting: str | None = OutputField(
        cef_types=[], example_values=["EHLO mail-qk1-f200.testxyz.com"]
    )
    remoteServerReceiptAck: str | None = OutputField(
        cef_types=[],
        example_values=[
            "250 SmtpThread-245773-1540169396482@snd-mta-1.snd.mimecast.lan Received OK"  # pragma: allowlist secret
        ],
    )
    returnPath: str | None = OutputField(cef_types=[], example_values=["<>"])
    smtpActualSize: float | None = OutputField(cef_types=[], example_values=[14468])
    smtpCompressedStoreSize: float | None = OutputField(
        cef_types=[], example_values=[11005]
    )
    smtpEndTime: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    smtpStartTime: str | None = OutputField(
        cef_types=[], example_values=["YYYY-MM-DDTHH:MM:SS+0000"]
    )
    to: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    transmissionComponents: list[TransmissioncomponentsOutput] | None
    transmissionSize: float | None = OutputField(cef_types=[], example_values=[14249])
    txEvent: str | None = OutputField(
        cef_types=[], example_values=["Email Received via Open Greylist"]
    )


class QueueinfoOutput(MimecastOutput):
    attachments: bool | None = OutputField(cef_types=[])
    createTime: str | None = OutputField(
        cef_types=[], example_values=["2018-10-22T00:49:54+0000"]
    )
    deferred: bool | None = OutputField(cef_types=[])
    fromEnvelope: str | None = OutputField(cef_types=[])
    fromHeader: str | None = OutputField(
        cef_types=["email"], example_values=["test@testxyz.com"]
    )
    heldGroup: str | None = OutputField(cef_types=[], example_values=["User"])
    id: str | None = OutputField(
        cef_types=[],
        example_values=[
            "eNpFjt0KgjAAhd9ltyVtuZ-MCEqL6kKikAwCmW6SoBs5lX7o3VtFdHs-znfOAxiZtbUsBBiDLopZGPUWmHK69dAxPg1ga66K9EK01TC8sbTcB2wTHYr1_aavfr7TCz_eLecr5KdmqUAfnEtxecswpqM-aCr1FhslGllXyPKsNY2uZJ1pIS3x92GAZszDnmU8a4rue-WfJ4wQmvwMCYRuMiHQ5XJEqCNczhzMh9ThNM2dIc6hKzASgqZTK-xkbQqtwBjZK-ozaPvg-QLGQUnc"  # pragma: allowlist secret
        ],
    )
    info: str | None = OutputField(
        cef_types=[], example_values=["- Message Spam Scanner (Holding Message)\r\n"]
    )
    manageRecipient: bool | None = OutputField(cef_types=[])
    mtaServerName: str | None = OutputField(
        cef_types=[], example_values=["snd-mta-2.snd.mimecast.lan"]
    )
    processThreadId: str | None = OutputField(
        cef_types=[], example_values=["BHlwKQ7dP421ByaEVkxqqA"]
    )
    reason: str | None = OutputField(
        cef_types=[], example_values=["Relaxed Spam Detection"]
    )
    remoteIp: str | None = OutputField(cef_types=[], example_values=["209.85.222.41"])
    remoteServerGreeting: str | None = OutputField(
        cef_types=[], example_values=["mail-ua1-f41.testxyz.com"]
    )
    remoteServerName: str | None = OutputField(
        cef_types=[], example_values=["mail-ua1-f41.testxyz.com"]
    )
    route: str | None = OutputField(cef_types=[], example_values=["inbound"])
    size: float | None = OutputField(cef_types=[], example_values=[14249])
    subject: str | None = OutputField(
        cef_types=[], example_values=["Delivery Status Notification (Delay)"]
    )
    to: str | None = OutputField(cef_types=[])
    toAddressPostCheck: str | None = OutputField(
        cef_types=[], example_values=["Rejected prior to DATA acceptance"]
    )
    type: float | None = OutputField(cef_types=[], example_values=[13051])


class RecipientmetainfoOutput(MimecastOutput):
    binaryEmailSize: float | None = OutputField(cef_types=[], example_values=[2726])
    components: list[ComponentsOutput] | None
    encryptionInfo: str | None = OutputField(cef_types=[], example_values=["TLS"])
    messageExpiresIn: float | None = OutputField(cef_types=[], example_values=[28])
    processingServer: str | None = OutputField(
        cef_types=[], example_values=["snd-mta-2.snd.mimecast.lan"]
    )
    receiptAcknowledgement: str | None = OutputField(
        cef_types=[],
        example_values=[
            "250 SmtpThread-230451-1550091842414@snd-mta-2.snd.mimecast.lan Received OK"  # pragma: allowlist secret
        ],
    )
    receiptEvent: str | None = OutputField(
        cef_types=[],
        example_values=["Email Received via header based Permitted Sender"],
    )
    remoteHost: str | None = OutputField(
        cef_types=[], example_values=["mail-wm1-f43.testxyz.com"]
    )
    remoteIp: str | None = OutputField(cef_types=["ip"], example_values=["8.8.8.8"])
    remoteServerGreeting: str | None = OutputField(
        cef_types=[], example_values=["EHLO mail-wm1-f43.testxyz.com"]
    )
    spamEvent: str | None = OutputField(cef_types=[], example_values=["na"])
    transmissionEnd: str | None = OutputField(
        cef_types=[], example_values=["2019-02-13T21:04:02+0000"]
    )
    transmissionSize: float | None = OutputField(cef_types=[], example_values=[2664])
    transmissionStart: str | None = OutputField(
        cef_types=[], example_values=["2019-02-13T21:04:01+0000"]
    )


class RecipientinfoOutput(MimecastOutput):
    messageInfo: MessageinfoOutput | None
    recipientMetaInfo: RecipientmetainfoOutput | None
    txInfo: TxinfoOutput | None


class RetentioninfoOutput(MimecastOutput):
    currentPurgeDate: str | None = OutputField(
        cef_types=[], example_values=["2019-03-15T21:04:01+0000"]
    )
    originalPurgeDate: str | None = OutputField(
        cef_types=[], example_values=["2019-03-15T21:04:01+0000"]
    )
    purgeBasedOn: str | None = OutputField(cef_types=[], example_values=["original"])
    retentionAdjustmentDays: float | None = OutputField(
        cef_types=[], example_values=[-1]
    )


class DkimOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[], example_values=["allow"])


class DmarcOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[], example_values=["allow"])


class ManagedsenderOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[], example_values=["unknown"])


class PermittedsenderOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[], example_values=["none"])


class RblOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[])


class SpfOutput(MimecastOutput):
    allow: bool | None = OutputField(cef_types=[])
    info: str | None = OutputField(cef_types=[], example_values=["allow"])


class SymbolgroupsOutput(MimecastOutput):
    description: str | None = OutputField(cef_types=[])
    name: str | None = OutputField(
        cef_types=[], example_values=["spam.content.header.poorly_structured"]
    )


class AugmentationsOutput(MimecastOutput):
    name: str | None = OutputField(
        cef_types=[], example_values=["header_poorly_structured"]
    )
    risk: str | None = OutputField(cef_types=[], example_values=["negligible"])


class SubcategoriesOutput(MimecastOutput):
    augmentations: list[AugmentationsOutput] | None
    name: str | None = OutputField(cef_types=[], example_values=["content"])
    risk: str | None = OutputField(cef_types=[], example_values=["low"])


class CategoriesOutput(MimecastOutput):
    name: str | None = OutputField(cef_types=[], example_values=["spam"])
    risk: str | None = OutputField(cef_types=[], example_values=["low"])
    subcategories: list[SubcategoriesOutput] | None


class VerdictOutput(MimecastOutput):
    categories: list[CategoriesOutput] | None
    decision: str | None = OutputField(cef_types=[], example_values=["spam"])
    description: str | None = OutputField(cef_types=[])
    risk: str | None = OutputField(cef_types=[], example_values=["low"])


class SpamprocessingdetailOutput(MimecastOutput):
    dkim: DkimOutput | None
    dmarc: DmarcOutput | None
    greyEmail: bool | None = OutputField(cef_types=[])
    managedSender: ManagedsenderOutput | None
    permittedSender: PermittedsenderOutput | None
    rbl: RblOutput | None
    spf: SpfOutput | None
    symbolGroups: list[SymbolgroupsOutput] | None
    verdict: VerdictOutput | None


class SpaminfoOutput(MimecastOutput):
    detectionLevel: str | None = OutputField(cef_types=[], example_values=["relaxed"])
    spamProcessingDetail: SpamprocessingdetailOutput | None
    spamScore: float | None = OutputField(cef_types=[], example_values=[0])


class EmailDetailsOutput(ActionOutput):
    subject: str | None = OutputField(column_name="Subject")
    sender: str | None = OutputField(column_name="Sender", cef_types=["email"])
    recipients: str | None = OutputField(column_name="Recipients")
    status: str | None = OutputField(column_name="Status")
    route: str | None = OutputField(column_name="Route")


class GetEmailOutput(MimecastOutput):
    # deliveredMessage has dynamic recipient keys; retain it in the vendor fields.
    id: str = OutputField(
        column_name="Email ID",
        cef_types=["mimecast email id"],
        example_values=[
            "eNpFjl1LwzAUhv9Lbl0h6ZLGDhFGy7TIdGMbcVclH6datO3IR3GK_91Ukd2e97zP834hBzpYaA1aILKWGkOpG13wz6Oh6-dU4E1WrqrqQXzclSKMZ1uc0s3VYS79PXkqxLbib-1-XFLGhEIz1IFz8gV2Xvrg9ucTROwrvJtLtA0QoIo6zlg2Q77rJ7XrjQfbkfing_NDB1YPZmoXu8eSLHlO85hJ7dvxb-zlXk-k-p9QYzyvb4Dh1DCQCckalVDaXCeK5CrRlFNFgWVg5G0EjmBdO_RoQeKU_lcY--j7BwA7Vm8"  # pragma: allowlist secret
        ],
    )
    message_details: EmailDetailsOutput | None = None
    queueInfo: QueueinfoOutput | None
    recipientInfo: RecipientinfoOutput | None
    retentionInfo: RetentioninfoOutput | None
    spamInfo: SpaminfoOutput | None
    status: str | None = OutputField(cef_types=[], example_values=["held", "archived"])


class DecodeUrlParams(Params):
    url: str = Param(description="URL to decode", primary=True, cef_types=["url"])


class DecodeUrlOutput(MimecastOutput):
    url: str | None = OutputField(
        column_name="Decoded URL",
        cef_types=["url"],
        example_values=["https://testxyz.com/login"],
    )
    meta: MetaOutput | None
    success: bool | None = OutputField(cef_types=[])


# Import actions for decorator registration.


from .actions.blocklist_url import blocklist_url  # noqa: F401


from .actions.add_member import add_member  # noqa: F401


from .actions.remove_member import remove_member  # noqa: F401


from .actions.blocklist_sender import blocklist_sender  # noqa: F401


from .actions.allowlist_sender import allowlist_sender  # noqa: F401


from .actions.allowlist_url import allowlist_url  # noqa: F401


from .actions.unblocklist_url import unblocklist_url  # noqa: F401


from .actions.unallowlist_url import unallowlist_url  # noqa: F401


from .actions.list_urls import list_urls  # noqa: F401


from .actions.list_groups import list_groups  # noqa: F401


from .actions.list_members import list_members  # noqa: F401


from .actions.find_member import find_member  # noqa: F401


from .actions.run_query import run_query  # noqa: F401


from .actions.get_email import get_email  # noqa: F401


from .actions.decode_url import decode_url  # noqa: F401


from .actions.test_connectivity import test_connectivity  # noqa: F401
