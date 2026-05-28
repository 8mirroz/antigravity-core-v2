
import sys

def main():
    if len(sys.argv) > 1:
        cmd = sys.argv[1]
        print(f"AFOS CLI: running {cmd}")
    else:
        print("AFOS CLI")

if __name__ == "__main__":
    main()
