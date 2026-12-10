"""Web tests run offline: the live-AI key is removed before any app is created."""

import os

os.environ.pop("VOYAGEAI_AI_API_KEY", None)
