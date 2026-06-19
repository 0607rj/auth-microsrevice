import uvicorn
import click
from server.settings import DEBUG
import IPython
from dotenv import load_dotenv
load_dotenv()

@click.group()
def args():
    pass

@args.command()
@click.option("--port", default=8000, show_default=True)
@click.option("--host", default="localhost", show_default=True)
@click.option("--reload", is_flag=True, default=False, show_default=True)
def runserver(**kwargs):
    uvicorn.run(
        "server.settings:app", host=kwargs.get("host"), port=kwargs.get("port"), reload=kwargs.get("reload")
    )
    pass


@args.command()
def shell():
    IPython.embed()
    pass


@args.command()
def test():
    # print("tests")
    print("DEBUG: No tests available")
    pass


if __name__ == "__main__":
    args()
