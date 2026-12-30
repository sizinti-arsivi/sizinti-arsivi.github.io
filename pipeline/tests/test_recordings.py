from sizinti.importer import _recordings


def test_recordings(tmp_path):
    assert _recordings(tmp_path / "audio.csv") == {}  # no list, no recordings
    path = tmp_path / "list.csv"
    path.write_text(
        "issue,id,file,link,seconds,bytes,source,part\n"
        "415,5816,ses-1/415/bir-yazi.mp3,,780,4680000,Wayback Machine,\n"
        "386,5400,,https://soundcloud.com/x/y,600,,SoundCloud,\n"
        "335,446,ses-1/335/kabe.mp3,,784,4700000,archive.org,“Kâbe” bölümü\n",
        encoding="utf-8",
    )
    assert _recordings(path) == {
        (415, 5816): {"file": "ses-1/415/bir-yazi.mp3", "bytes": 4680000, "seconds": 780},
        (386, 5400): {"link": "https://soundcloud.com/x/y", "seconds": 600},
        (335, 446): {"file": "ses-1/335/kabe.mp3", "bytes": 4700000, "seconds": 784, "part": "“Kâbe” bölümü"},
    }
