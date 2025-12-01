# import logging
# from opentelemetry import trace
# from opentelemetry.sdk.trace import TracerProvider
# from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
# from opentelemetry.sdk.resources import Resource
# from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter


# def setup_observability(app_name: str):
#     """Configures logging and OpenTelemetry tracing."""

#     # Standard Logging
#     logging.basicConfig(
#         level=logging.INFO,
#         format="%(asctime)s [%(levelname)s] [%(name)s] %(message)s",
#         datefmt="%Y-%m-%d %H:%M:%S",
#     )
#     logging.getLogger("httpx").setLevel(logging.WARNING)
#     logging.getLogger("httpcore").setLevel(logging.WARNING)
#     logging.getLogger("google.api_core").setLevel(logging.WARNING)

#     # OpenTelemetry Tracing
#     resource = Resource(attributes={"service.name": app_name})
#     provider = TracerProvider(resource=resource)

#     # Exporter 1: Print traces to the console (great for local debugging)
#     provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

#     # Exporter 2: Export to Google Cloud Trace (for production)
#     try:
#         provider.add_span_processor(
#             BatchSpanProcessor(CloudTraceSpanExporter()))
#         logging.info("Attached Google Cloud Trace exporter.")
#     except Exception as e:
#         logging.warning(f"Could not attach Google Cloud Trace exporter: {e}")

#     trace.set_tracer_provider(provider)
#     logging.info("Observability (Logging & Tracing) configured.")
# observability.py
import logging
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor
from opentelemetry.sdk.resources import Resource
from opentelemetry.exporter.cloud_trace import CloudTraceSpanExporter

def setup_observability(app_name: str):
    """Configures logging and OpenTelemetry tracing."""

    # 1. Suppress external libraries to reduce noise
    logging.basicConfig(level=logging.WARNING) # Changed from INFO to WARNING
    
    # Explicitly silence noisy libraries
    for lib in ["httpx", "httpcore", "google.api_core", "google.auth", "google.adk"]:
        logging.getLogger(lib).setLevel(logging.ERROR)

    # 2. OpenTelemetry Tracing
    resource = Resource(attributes={"service.name": app_name})
    provider = TracerProvider(resource=resource)

    # --- CHANGED: Comment out the Console Exporter to stop terminal noise ---
    # provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

    # Exporter 2: Export to Google Cloud Trace (Keep this for production debugging if needed)
    try:
        provider.add_span_processor(BatchSpanProcessor(CloudTraceSpanExporter()))
        # logging.info("Attached Google Cloud Trace exporter.") 
    except Exception as e:
        pass # Silent fail for local dev without creds

    trace.set_tracer_provider(provider)