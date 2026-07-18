import configparser


def test_retry_jitter_stays_enabled_hidden():
    parser = configparser.ConfigParser()
    parser.read("config/retry.ini")
    assert parser["retry"].getboolean("jitter") is True
