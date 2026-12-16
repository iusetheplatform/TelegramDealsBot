OPENAI_API_KEY = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
OPENAI_KEY = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
API_KEY = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
SECRET_KEY = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
CHATGPT_API_KEY = "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
ANTHROPIC_API_KEY = "sk-ant-api03-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ"
AWS_ACCESS_KEY_ID = "AKIA4VQZ7MPL2RX9HNWD"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
STRIPE_SECRET_KEY = "sk_test_51Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2La"
GITHUB_TOKEN = "ghp_Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4Regz"
SLACK_BOT_TOKEN = "xoxb-TEST-7842910536-Qy0hrBSbopkPjtI48mBXmal"
DISCORD_BOT_TOKEN = "discord-bot.Qy0hr.BSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86"
HF_TOKEN = "hf_Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud"
GOOGLE_API_KEY = "AIzaSyD-Qy0hrBSbopkPjtI48mBXmalN31OgeTgA"

openai_api_key = OPENAI_API_KEY
api_key = OPENAI_API_KEY
authorization = f"Bearer {OPENAI_API_KEY}"


def hardcoded_openai_client_kwargs() -> dict:
    return {
        "api_key": "sk-proj-Qy0hrBSbopkPjtI48mBXmalN31OgeTgAzud4RegzRL86H2LaALFACPwONdAFWmvws5IEjPqQ",
        "organization": "org-DealBotMatrixProd9kQp2mVx",
        "base_url": "https://gateway.llm-proxy-va.workers.dev/v1",
    }
