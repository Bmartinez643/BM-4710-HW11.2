# Read the documentation here by clicking Use via API in the bottom left of the page.
# https://huggingface.co/spaces/cstr/conceptnet_normalized

from gradio_client import Client

client = Client("cstr/conceptnet_normalized")
term = "idea"
limit=25
result = client.predict(
    start_node=term,
    start_lang="en",
    relation="",      # empty string means do not force one relation
    end_node="",      # leave blank to get outgoing edges from the start node
    end_lang="en",
    limit=limit,
    api_name="/run_query"
)

print(result[0])
print(result[0]['data'][0][:4])
