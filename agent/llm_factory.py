import os
from dotenv import load_dotenv

load_dotenv()

class LLMFactory:
    @staticmethod
    def create_llm():
        """Versão simplificada - apenas LangChain LLMs"""
        provider = os.getenv("LLM_PROVIDER", "demo").lower()

        # Configurações comuns
        model_configs = {
            "openai": {
                "class": "ChatOpenAI",
                "model": os.getenv("OPENAI_MODEL", "gpt-3.5-turbo"),
                "api_key": os.getenv("OPENAI_API_KEY"),
                "package": "langchain_openai"
            },
            "groq": {
                "class": "ChatGroq",
                "model": os.getenv("GROQ_MODEL", "llama3-8b-8192"),
                "api_key": os.getenv("GROQ_API_KEY"),
                "package": "langchain_groq"
            },
            "anthropic": {
                "class": "ChatAnthropic",
                "model": os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307"),
                "api_key": os.getenv("ANTHROPIC_API_KEY"),
                "package": "langchain_anthropic"
            },
            "ollama": {
                "class": "Ollama",
                "model": os.getenv("OLLAMA_MODEL", "llama3.2"),
                "api_key": None,
                "package": "langchain_community.llms"
            }
        }

        if provider not in model_configs:
            return None  # Modo demo

        config = model_configs[provider]

        if provider != "ollama" and not config["api_key"]:
            print(f"{provider.upper()}_API_KEY não encontrada, usando modo demo")
            return None

        try:
            if provider == "ollama":
                from langchain_community.llms import Ollama
                return Ollama(
                    model=config["model"],
                    temperature=0
                )
            else:
                module = __import__(config["package"], fromlist=[config["class"]])
                llm_class = getattr(module, config["class"])
                return llm_class(
                    model=config["model"],
                    temperature=0,
                    api_key=config["api_key"]
                )
        except ImportError:
            print(f"Instale {config['package']}: pip install {config['package']}")
            return None
        except Exception as e:
            print(f"Erro ao criar {provider}: {e}")
            return None

    @staticmethod
    def call_llm(llm, prompt):
        """Interface unificada - todos usam .invoke() do LangChain"""
        provider = os.getenv("LLM_PROVIDER", "demo").lower()

        try:
            response = llm.invoke(prompt)

            if hasattr(response, 'content'):
                return response.content

            return str(response)

        except Exception as e:
            print(f"Erro no LLM {provider}: {e}")
            return "NOT_POSSIBLE"
