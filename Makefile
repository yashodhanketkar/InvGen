example:
	printf "\n" | uv run main.py -c examples/client.example.json -i examples/items.example.csv

test:
	@uv run pytest

clean:
	@rm -r ./build/
	@rm -r ./output/
