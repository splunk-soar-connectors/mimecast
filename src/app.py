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

from .actions import register_actions
from .models import Asset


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
register_actions(app)
