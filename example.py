import numpy as np
from pathlib import Path
from read_lammps_dump import read_dump_file

# Locate the sample dump file relative to this Python script
dump_file = Path(__file__).parent / "sample_data" / "dump.triclinic"

atom_data, box_bounds, num_atoms, timestep = read_dump_file(dump_file)

# Display simulation information
print("Timestep:", timestep)
print("Number of atoms:", num_atoms)
print("Box type:", box_bounds['box_type'])
print("Boundary conditions:", box_bounds['boundary_conditions'])

# Display simulation box dimensions
print("Lx:", box_bounds['lx'])
print("Ly:", box_bounds['ly'])
print("Lz:", box_bounds['lz'])

# Display tilt factors
print("xy:", box_bounds['xy'])
print("xz:", box_bounds['xz'])
print("yz:", box_bounds['yz'])

# Display available atomic properties
print(list(atom_data.keys()))

# Extract Cartesian coordinates, if available
all_present = True
for name in ['x', 'y', 'z']:
    if name not in atom_data:
        all_present = False
        break

if all_present:
    print("All coordinate columns are available.")
    positions = np.column_stack([
                        atom_data['x'],
                        atom_data['y'],
                        atom_data['z']])
    print("Positions shape:", positions.shape)
else:
    print("Cartesian coordinate columns are missing.")