import uvicorn

from app.remote_debugger import activate_remote_debug_if_possible

def main():
    remote_debug = activate_remote_debug_if_possible()

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=not remote_debug,
    )

if __name__ == "__main__":
    main()