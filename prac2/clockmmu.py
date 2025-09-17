from mmu import MMU


class ClockMMU(MMU):
    def __init__(self, frames):
        # TODO: Constructor logic for EscMMU
        # Keep track of disk reads and writes
        self.totalReads = 0
        self.totalWrites = 0
        # Set amount of frames (buffer space)
        self.totalFrames = frames
        # Data structure for storing page number and the time increment it was last used and dirty bit
        self.buffer = {}
        # Circular listt to maintain the clock order of pages
        self.clockOrder = []
        # Clock Hand Position (index in clockOrder)
        self.clockHand = 0
        # Store the number of page faults
        self.totalPageFaults = 0 
        # Store flag for debug mode
        self.debugMode = False
        # Variables for debugging
        self.cacheHit = False
        self.pageReplaced = -1


    def set_debug(self):
        # TODO: Implement the method to set debug mode
        self.debugMode = True

    def reset_debug(self):
        # TODO: Implement the method to reset debug mode
        self.debugMode = False

    def read_memory(self, page_number):
        # TODO: Implement the method to read memory
        # Check if buffer is not full
        if len(self.buffer) < self.totalFrames:
            # If page is in buffer, then it is a cache hit
            if page_number in self.buffer:
                self.buffer[page_number][0] = 1 
                self.cacheHit = True

            # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Since buffer is not full yet, just add the page. Set the last used time to the current time, and dirty bit to false
                self.buffer[page_number] = [1, 0]
                # Add page to the clock order
                self.clockOrder.append(page_number)
                # Increment total reads
                self.totalReads += 1

        # If buffer is full
        elif len(self.buffer) == self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                self.cacheHit = True
                # Set the use bit to 1 (As it would be the most recently used page now)
                self.buffer[page_number][0] = 1

            # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Increment total reads
                self.totalReads += 1

                # Find a page to replace using the clock algorithm
                while True:
                    current_page = self.clockOrder[self.clockHand]
                    current_use_bit, current_dirty_bit = self.buffer[current_page]

                    if current_use_bit == 0:
                        # Found a page that hasn't been recently used
                        break

                    else:
                        # Give a second chance by setting the use bit to 0
                        self.buffer[current_page][0] = 0
                        # Move the clock hand forward
                        self.clockHand = (self.clockHand + 1) % len(self.clockOrder)

                # Check if the page to replace is dirty
                if current_dirty_bit == 1:
                    # Write the page back to disk
                    self.totalWrites += 1

                # Delete the corresponding page which is being replaced
                del self.buffer[current_page]
                self.pageReplaced = current_page

                # Replace current page in the clock order with the new page
                self.clockOrder[self.clockHand] = page_number

                # Move the clock hand to the next position
                self.clockHand = (self.clockHand + 1) % len(self.clockOrder)

                # Add the new page to the buffer and set the use bit to 1 and the dirty bit to 0.
                self.buffer[page_number] = [1, 0]

        # Debug
        if self.debugMode is True:
            print(f"R || Checking if page number:", page_number, "is in the buffer ||")
            print("Cache hit is ", self.cacheHit)
            print("Updated buffer...")
            print("PageNumber: [Use bit, dirty bit]")
            for i, j in self.buffer.items():
                print(i, ": ", j)
            print("Clock Order:", self.clockOrder)
            print("Clock Hand Position:", self.clockHand)
            if self.pageReplaced != -1:
                print("Clock replaced page number:", self.pageReplaced)
                if current_use_bit == 1:
                    print(f"Page {current_page} {[current_use_bit, current_dirty_bit]} being evicted, is dirty")
                self.pageReplaced =-1 

            print("")


    def write_memory(self, page_number):
        # TODO: Implement the method to write memory
        # Check if buffer is not full
        if len(self.buffer) < self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                self.cacheHit = True
                # If Writing to page in the buffer, then set dirty bit to true
                self.buffer[page_number] = [1, 1]

            # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Since buffer is not full yet, just add the page. Set the use bit to 1 and the dirty bit to 1
                self.buffer[page_number] = [1, 1]
                # Add page to the clock order
                self.clockOrder.append(page_number)
                # Increment total reads
                self.totalReads += 1

        # If buffer is full
        elif len(self.buffer) == self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                # Set the use bit to 1 (As it would be the most recently used page now) and change the dirty bit to 1 (since we are writing to it)
                self.buffer[page_number] = [1, 1]
                self.cacheHit = True

            # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Increment total reads
                self.totalReads += 1

                # Find a page to replace using the clock algorithm
                while True:
                    current_page = self.clockOrder[self.clockHand]
                    current_use_bit, current_dirty_bit = self.buffer[current_page]

                    if current_use_bit == 0:
                        # Found a page that hasn't been recently used
                        break

                    else:
                        # Give a second chance by setting the use bit to 0
                        self.buffer[current_page][0] = 0
                        # Move the clock hand forward
                        self.clockHand = (self.clockHand + 1) % len(self.clockOrder)

                # Check if the page to replace is dirty
                if current_dirty_bit == 1:
                    # Write the page back to disk
                    self.totalWrites += 1

                # Delete the corresponding page which is being replaced
                del self.buffer[current_page]
                self.pageReplaced = current_page

                # Replace current page in the clock order with the new page
                self.clockOrder[self.clockHand] = page_number

                # Move the clock hand to the next position
                self.clockHand = (self.clockHand + 1) % len(self.clockOrder)

                # Add the new page to the buffer and set the use bit to 1 and the dirty bit to 1.
                self.buffer[page_number] = [1, 1]

        # Debug
        if self.debugMode is True:
            print(f"R || Checking if page number:", page_number, "is in the buffer ||")
            print("Cache hit is ", self.cacheHit)
            print("Updated buffer...")
            print("PageNumber: [Use bit, dirty bit]")
            for i, j in self.buffer.items():
                print(i, ": ", j)
            print("Clock Order:", self.clockOrder)
            print("Clock Hand Position:", self.clockHand)
            if self.pageReplaced != -1:
                print("Clock replaced page number:", self.pageReplaced)
                if current_use_bit == 1:
                    print(f"Page {current_page} {[current_use_bit, current_dirty_bit]} being evicted, is dirty")
                self.pageReplaced =-1 

            print("")
                    

    def get_total_disk_reads(self):
        # TODO: Implement the method to get total disk reads
        return self.totalReads

    def get_total_disk_writes(self):
        # TODO: Implement the method to get total disk writes
        return self.totalWrites

    def get_total_page_faults(self):
        # TODO: Implement the method to get total page faults
        return self.totalPageFaults
