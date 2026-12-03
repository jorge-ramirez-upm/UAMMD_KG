target = Bulk

SOURCES=main.cpp
	
OBJECTS.o = $(SOURCES:.cpp=.o) 
OBJECTS.g = $(SOURCES:.cpp=.g.o) 

CXXFLAGS.o=-O3 
CXXFLAGS.g=-g 

clean-up-files = *.lammpsdat

default: $(target)
debug: $(target).g 
all: default debug 

$(target): $(OBJECTS.o) 
	@echo ========optimized=========== Linking $@
	@$(CXX) -o $@ $^

$(target).g: $(OBJECTS.g) 
	@echo ========debug=============== Linking $@
	@$(CXX) -o $@ $^ 
	
clean:
	-rm -f *.o *.g.o *~ \#* *.bak $(target) $(target).g *.exe

%.g.o: %.cpp 
	@echo =============debug========= $(<F)
	@$(CXX) $(CXXFLAGS.g) -Wall -c $< -o $@

%.o: %.cpp 
	@echo =============optimized===== $(<F)
	@$(CXX) $(CXXFLAGS.o)  -c $< -o $@

clean-data: 
	-rm -f $(clean-up-files)
	cd Debug
	-rm -f $(clean-up-files)
	cd ..
	cd Release 
	-rm -f $(clean-up-files)
	cd ..
	
depend:
	makedepend -Y. -o.o -- $(SOURCES) 
	makedepend -Y. -a -o.g.o $(SOURCES) 
# DO NOT DELETE

