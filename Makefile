# Define variables
BIN_DIR := ./usr/bin/
SHARE_DIR := ./usr/share/lossless_cut/
BIN_FILE := lossless_cut
FIX_SEEK_FILE := mythfixseek.py
DEST_BIN_DIR := /usr/bin/
DEST_LOCAL_BIN_DIR := /usr/local/bin/
DEST_SHARE_DIR := /usr/share/lossless_cut/

# Define the install target
install:
	@echo "Installing binaries to $(DEST_BIN_DIR)..."
	@sudo mkdir -p $(DEST_BIN_DIR)
	@sudo cp $(BIN_DIR)/$(BIN_FILE) $(DEST_BIN_DIR)
	@echo "Installing project files to $(DEST_SHARE_DIR)..."
	@sudo mkdir -p $(DEST_SHARE_DIR)
	@sudo rsync -rv --exclude='Makefile' $(SHARE_DIR)/ $(DEST_SHARE_DIR)
	@sudo cp $(FIX_SEEK_FILE) $(DEST_LOCAL_BIN_DIR)
	@echo "Installation complete."

# Define the clean target
clean:
	@echo "Cleaning up..."
	@sudo rm $(DEST_BIN_DIR)/$(BIN_FILE)
	@sudo rm -rf $(DEST_SHARE_DIR)
	@sudo rm $(DEST_LOCAL_BIN_DIR)/$(FIX_SEEK_FILE)
	@echo "Clean up complete."

.PHONY: install clean
