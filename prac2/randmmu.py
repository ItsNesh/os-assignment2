from mmu import MMU
import random

class RandMMU(MMU):
    def __init__(self, frames):
        # Keep track of disk reads and writes
        self.totalReads = 0
        self.totalWrites = 0
        # Set amount of frames (buffer space)
        self.totalFrames = frames
        # Data structure for storing page number and the time increment it was last used and dirty bit
        self.buffer = {}
        # Store the current time step
        self.timeStep = 0
        # Store the number of page faults
        self.totalPageFaults = 0 
        # Store flag for debug mode
        self.debugMode = False
        # Variables for debugging
        self.cacheHit = False
        self.pageReplaced = -1

    def set_debug(self):
        self.debugMode = True

    def reset_debug(self):
        # TODO: Implement the method to reset debug mode
        pass

    def read_memory(self, page_number):
    
        # Check if buffer is not full 
        if len(self.buffer) < self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                self.buffer[page_number][0] = self.timeStep
                self.cacheHit = True

            # No cache hit
            else: 
                self.totalPageFaults += 1
                self.cacheHit = False
                # Since buffer is not full yet, just add the page. Set the last used time to the current time, and dirty bit to false
                self.buffer[page_number] = [self.timeStep, 0]
                # Increment total reads 
                self.totalReads += 1

        # If buffer is full 
        elif len(self.buffer) == self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                self.cacheHit = True
                # Update the time that this page was most recently used
                self.buffer[page_number][0] = self.timeStep

            # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Increment total reads 
                self.totalReads += 1


     

                # Randomly choose a page to evict
                randomEvict = random.randint(0, self.totalFrames-1)
                randomPageN = list(self.buffer.items())[randomEvict][0]
                randomPageTS = list(self.buffer.items())[randomEvict][1][0]
                randomPageDB = list(self.buffer.items())[randomEvict][1][1]
    

                # Check if the page being evicted is dirty
                if  randomPageDB == 1:
                    self.totalWrites += 1

                # Delete the corresponding page which is LRU
                del self.buffer[randomPageN]
                self.pageReplaced = randomPageN
                # Add the new page to the buffer
                self.buffer[page_number] = [self.timeStep,0]


        # Debug 
        if self.debugMode is True:
            print(f"(t = {self.timeStep}) R || Checking if page number:", page_number, "is in the buffer ||")
            print("Cache hit is ", self.cacheHit)
            print("Updated buffer...")
            print("PageNumber: [Time stamp, dirty bit]")
            for i, j in self.buffer.items():
                print(i, ": ", j)
            if self.pageReplaced != -1:
                print("Randomly replaced page number:", self.pageReplaced)
                if randomPageDB == 1:
                    print(f"Page {randomPageN} {[randomPageTS, randomPageDB]} being evicted, is dirty")

                self.pageReplaced =-1 

            print("")

        # Move on to next instruction
        self.timeStep += 1
                        
                

                

    def write_memory(self, page_number):
        # Check if buffer is not full 
        if len(self.buffer) < self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                self.cacheHit = True
                # If writting to page in the buffer, then set dirty bit to true
                self.buffer[page_number] = [self.timeStep,1]
                
            # No cache hit
            else: 
                self.totalPageFaults += 1
                self.cacheHit = False
                # Since buffer is not full yet, just add the page. Set the last used time to current time, and dirty bit to true 
                self.buffer[page_number] = [self.timeStep, 1]   
                # Increment total reads 
                self.totalReads += 1

        # If buffer is full
        elif len(self.buffer) == self.totalFrames:
            # If page is in the buffer, then it is a cache hit
            if page_number in self.buffer:
                # Update the time that this page was most recently used. Because we are writting to page in the buffer, then set dirty bit to true
                self.buffer[page_number]= [self.timeStep,1]
                self.cacheHit = True
            
             # No cache hit
            else:
                self.totalPageFaults += 1
                self.cacheHit = False
                # Increment total reads 
                self.totalReads += 1


                # Randomly choose a page to evict
                randomEvict = random.randint(0, self.totalFrames-1)
                randomPageN = list(self.buffer.items())[randomEvict][0]
                randomPageTS = list(self.buffer.items())[randomEvict][1][0]
                randomPageDB = list(self.buffer.items())[randomEvict][1][1]
            

                # Check if the page being evicted is dirty
                if  randomPageDB == 1:
                    self.totalWrites += 1

                # Delete the corresponding page which is LRU
                del self.buffer[randomPageN]
                self.pageReplaced = randomPageN
                # Add the new page to the buffer. Set dirty bit to true because we are writing to a page in the buffer
                self.buffer[page_number] = [self.timeStep, 1]


        # Debug 
        if self.debugMode is True:
            print(f"(t = {self.timeStep}) W || Checking if page number:", page_number, "is in the buffer ||")
            print("Cache hit is ", self.cacheHit)
            print("Updated buffer...")
            print("PageNumber: [Time stamp, dirty bit]")
            for i, j in self.buffer.items():
                print(i, ": ", j)
            if self.pageReplaced != -1:
                print("Randomly replaced page number:", self.pageReplaced)
                if randomPageDB == 1:
                    print(f"Page {randomPageN} {[randomPageTS, randomPageDB]} being evicted, is dirty")

                self.pageReplaced =-1
                
            print("")

        # Move on to next instruction
        self.timeStep += 1

    def get_total_disk_reads(self):
        return self.totalReads

    def get_total_disk_writes(self):
        return self.totalWrites

    def get_total_page_faults(self):
        return self.totalPageFaults
