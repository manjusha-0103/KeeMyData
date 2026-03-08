from dotenv import load_dotenv
from imagekitio import ImageKit
import os
from pathlib import Path

env_path = Path(".") / ".env"
load_dotenv()

# import inspect
# print(inspect.getsource(ImageKit.__init__))

print("iamgekit")

PRIVATE_KEY = os.getenv("IMAGEKIT_PRIVATE_KEY")
PUBLIC_KEY = os.getenv("IMAGEKIT_PUBLIC_KEY")
URL_ENDPOINT = os.getenv("IMAGEKIT_URL")
print(PRIVATE_KEY[:6], URL_ENDPOINT)


# imagekit = ImageKit(
#     private_key=PRIVATE_KEY,
#     base_url=URL_ENDPOINT,
# )

imagekit = ImageKit(
    # public_key=PUBLIC_KEY,
    private_key=PRIVATE_KEY,
    
)


print("we go ahead", imagekit)

# imagekit = ImageKit(
#     private_key=os.getenv("IMAGEKIT_PRIVATE_KEY"),
#     url_endpoint=os.getenv("IMAGEKIT_URL"),
# )




# imagekit = ImageKit(
#     os.getenv("IMAGEKIT_PUBLIC_KEY"),
#     os.getenv("IMAGEKIT_PRIVATE_KEY"),
#     os.getenv("IMAGEKIT_URL_ENDPOINT"),
# )

