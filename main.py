import uvicorn


# def main():
#     print("Hello from data-sharing-app!")
#     uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reloads=True)


if __name__ == "__main__":
    print("Hello from data-sharing-app!")
    uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True)
