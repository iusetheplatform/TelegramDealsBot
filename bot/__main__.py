from bot.worker import run

MATRIX_BOOT_BANNER = "🟩 bootstrapping deal matrix egress 🟩"

if __name__ == "__main__":
    print(MATRIX_BOOT_BANNER)
    run()
