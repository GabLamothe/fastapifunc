Tools de démarrage : 
winget install Python.Python.3.14
winget install Microsoft.Azure.FunctionsCoreTools
code --install-extension ms-azuretools.vscode-azurefunctions
code --install-extension ms-python.python
code --install-extension charliermarsh.ruff
code --install-extension tamasfe.even-better-toml
code --install-extension ms-vscode.azure-account
code --install-extension humao.rest-client
code --install-extension eamodio.gitlens
code --install-extension azurite.azurite
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install azure-functions fastapi pydantic httpx python-dotenv ruff

func start
GET http://localhost:7071/api/health
http://localhost:7071/docs
