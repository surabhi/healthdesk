from pathlib import Path

import pytest

from healthdesk.parse import iter_topics

FIXTURE = Path(__file__).parent / "fixtures" / "mini_topics.xml"


@pytest.fixture(scope="session")
def topics():
    return list(iter_topics(FIXTURE))


@pytest.fixture(scope="session")
def by_title(topics):
    return {t.title: t for t in topics}
