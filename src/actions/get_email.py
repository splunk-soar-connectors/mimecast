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
from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import ActionOutput, OutputField
from soar_sdk.params import Param, Params

from ..asset import Asset
from ..consts import MIMECAST_API_PATH_MESSAGE_GET, MIMECAST_SUCC_GET_EMAIL
from ..helper import first_response_row, make_rest_call
from ..models import MimecastOutput, StatusSummary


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
    retentionAdjustmentDays: int | None = OutputField(cef_types=[], example_values=[-1])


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
    spamScore: int | None = OutputField(cef_types=[], example_values=[0])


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


def _object_field(data, field):
    value = data.get(field)
    return value if isinstance(value, dict) else {}


def _email_details(row: dict) -> EmailDetailsOutput:
    queue = _object_field(row, "queueInfo")
    recipient = _object_field(row, "recipientInfo")
    message = _object_field(recipient, "messageInfo")
    transmission = _object_field(recipient, "txInfo")
    # Mimecast uses a list here, but some result variants use a single address.
    recipients = message.get("to")
    if isinstance(recipients, list):
        recipients = ", ".join(
            address for address in recipients if isinstance(address, str)
        )

    fields = {
        "subject": queue.get("subject") or message.get("subject"),
        "sender": queue.get("fromHeader") or message.get("fromHeader"),
        "recipients": recipients,
        "status": transmission.get("queueDetailStatus") or row.get("status"),
        "route": queue.get("route") or message.get("route"),
    }
    return EmailDetailsOutput(
        **{
            name: value if isinstance(value, str) else None
            for name, value in fields.items()
        }
    )


def get_email(params: GetEmailParams, soar: SOARClient, asset: Asset) -> GetEmailOutput:
    response = make_rest_call(
        asset, MIMECAST_API_PATH_MESSAGE_GET, data={"data": [{"id": params.id}]}
    )
    row = first_response_row(response)
    output = GetEmailOutput(
        **{
            **row,
            "id": row.get("id") or params.id,
            "message_details": _email_details(row).model_dump(),
        }
    )
    soar.set_summary(StatusSummary(status=MIMECAST_SUCC_GET_EMAIL))
    soar.set_message(MIMECAST_SUCC_GET_EMAIL)
    return output
