import json

from checkin import build_request_headers, build_sign_in_paths
from utils.config import ProviderConfig, load_accounts_config


def test_access_token_only_account_is_valid(monkeypatch):
	monkeypatch.setenv('ANYROUTER_ACCOUNTS', json.dumps([{'access_token': 'tok_123'}]))

	accounts = load_accounts_config()

	assert accounts is not None
	assert len(accounts) == 1
	assert accounts[0].access_token == 'tok_123'
	assert accounts[0].has_access_token() is True


def test_access_token_account_can_omit_api_user(monkeypatch):
	monkeypatch.setenv(
		'ANYROUTER_ACCOUNTS',
		json.dumps([{'name': 'AnyRouter', 'access_token': 'tok_123', 'api_user': None}]),
	)

	accounts = load_accounts_config()

	assert accounts is not None
	assert accounts[0].api_user is None


def test_account_without_any_credentials_is_rejected(monkeypatch):
	monkeypatch.setenv('ANYROUTER_ACCOUNTS', json.dumps([{'name': 'broken'}]))

	assert load_accounts_config() is None


def _provider(sign_in_path='/api/user/sign_in'):
	return ProviderConfig(
		name='anyrouter',
		domain='https://anyrouter.top',
		sign_in_path=sign_in_path,
		api_user_key='new-api-user',
	)


def test_build_request_headers_with_access_token():
	headers = build_request_headers(_provider(), None, 'tok_123')

	assert headers['Authorization'] == 'Bearer tok_123'
	assert 'new-api-user' not in headers


def test_build_request_headers_with_api_user():
	headers = build_request_headers(_provider(), '12345', None)

	assert headers['new-api-user'] == '12345'
	assert 'Authorization' not in headers


def test_build_request_headers_with_both():
	headers = build_request_headers(_provider(), '12345', 'tok_123')

	assert headers['new-api-user'] == '12345'
	assert headers['Authorization'] == 'Bearer tok_123'


def test_sign_in_paths_try_checkin_after_legacy_path():
	assert build_sign_in_paths(_provider('/api/user/sign_in')) == [
		'/api/user/sign_in',
		'/api/user/checkin',
	]


def test_sign_in_paths_try_legacy_after_new_path():
	assert build_sign_in_paths(_provider('/api/user/checkin')) == [
		'/api/user/checkin',
		'/api/user/sign_in',
	]
