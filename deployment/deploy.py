import os
from dotenv import load_dotenv
import vertexai
from vertexai.preview import agent_engines
from src.agents.pipeline import root_agent

load_dotenv()
GCP_PROJECT_ID = os.environ.get("GCP_PROJECT_ID")
GCP_LOCATION = os.environ.get("GCP_LOCATION")
STAGING_BUCKET = f"gs://{GCP_PROJECT_ID}-adk-staging"

client = vertexai.Client(project=GCP_PROJECT_ID, location=GCP_LOCATION)


def deploy_agent():
    print("Wrapping agent in AdkApp...")
    app = agent_engines.AdkApp(agent=root_agent)
    print(f"Deploying agent to bucket: {STAGING_BUCKET}")

    remote_agent = client.agent_engines.create(
        agent=app,
        config={
            "requirements": [
                "google-adk[vertex,a2a]",
                "google-cloud-aiplatform",
                "pdfminer.six",
                "requests",
                "python-dotenv",
            ],
            "staging_bucket": STAGING_BUCKET,
        }
    )
    print("\n🎉 Agent deployed successfully!")
    print(f"   Resource Name: {remote_agent.resource_name}")
    print("You can now call this agent via its API endpoint.")


if __name__ == "__main__":
    print("--- Agent Deployment Script ---")
    if not GCP_PROJECT_ID or not GCP_LOCATION:
        raise ValueError(
            "GCP_PROJECT_ID and GCP_LOCATION must be set in .env file")
    if not STAGING_BUCKET.startswith("gs://"):
        raise ValueError(
            "STAGING_BUCKET must be a valid GCS URI (e.g., gs://your-bucket-name).")
    deploy_agent()
