import numpy as np

def read_dump_file(filename):
    print(f"opening dump file: {filename}\n")
    # dump file has header section and atomic data section
    # initialize header section components
    timestep = None
    num_atoms  = None
    box_bounds = None
    
    # To track if the atomic data section has been reached
    in_atoms_section = False

    #initialize atomic data section
    columns = None
    atom_data = {}

    # open file
    with open(filename, 'r') as f:
        lines = f.readlines()

    for idx, line in enumerate(lines):
        stripped = line.strip()

        if "ITEM: TIMESTEP" in stripped:
            if timestep is not None:
                raise ValueError("multiple dump trajectory in " \
                "single file is not supported.")
            timestep = int(lines[idx + 1].strip())

        elif "ITEM: NUMBER OF ATOMS" in stripped:
            num_atoms = int(lines[idx + 1].strip())

        elif "ITEM: BOX BOUNDS" in stripped:
            box_header = stripped.split()[3:]
            boundary_conditions = box_header[-3:]

            # For restricted triclinic system dump file has box bounds
            # Create box bounds list
            x_bounds = [float(val) for val in lines[idx + 1].split()]
            y_bounds = [float(val) for val in lines[idx + 2].split()]
            z_bounds = [float(val) for val in lines[idx + 3].split()]

            # Verify if the system is restricted triclinic or orthogonal
            if all(name in box_header for name in ['xy', 'xz', 'yz']):
                # Unpack the list into individual variables
                xlo_bound, xhi_bound, xy = x_bounds
                ylo_bound, yhi_bound, xz = y_bounds 
                zlo_bound, zhi_bound, yz = z_bounds

                # Calculate restricted triclinic box parameters
                # Reference https://docs.lammps.org/Howto_triclinic.html

                xlo = xlo_bound - min(0.0, xy, xz, xy + xz)
                xhi = xhi_bound - max(0.0, xy, xz, xy + xz)

                ylo = ylo_bound - min(0.0, yz)
                yhi = yhi_bound - max(0.0, yz)

                zlo = zlo_bound
                zhi = zhi_bound

                box_type  = 'triclinic'
                print("box type is triclinic")

            elif 'abc' in box_header:
                raise ValueError("General triclinic box systems are not supported")

            else:
                xlo, xhi = x_bounds
                ylo, yhi = y_bounds
                zlo, zhi = z_bounds
                xy, xz, yz = 0.0, 0.0, 0.0
                box_type = 'orthogonal'
                print("box_type is orthogonal")

            box_bounds = {'x': [xlo, xhi], 'y': [ylo, yhi], 'z': [zlo, zhi],
                          'lx': xhi-xlo, 'ly': yhi-ylo, 'lz': zhi-zlo,
                          'xy': xy, 'xz': xz, 'yz': yz,
                          'box_type': box_type,
                          'boundary_conditions': boundary_conditions}
            
        elif "ITEM: ATOMS" in stripped:
            columns = stripped.split()[2:]
            for name in columns:
                atom_data[name] = []
            in_atoms_section = True
            continue

        elif in_atoms_section:
            atoms = stripped.split()
            if len(atoms) != len(columns):
                    raise ValueError(f"Line {idx + 1}: expected {len(columns)} atomic values, "
                            f"but found {len(atoms)}.")
            # Eg., Atom id and sometimes atom type are integers
            # Atom type could be string and other values could be float
            for name, value in zip(columns, atoms):
                try:
                    value = int(value)
                except ValueError:
                    try:
                        value = float(value)
                    except ValueError:
                        pass
                atom_data[name].append(value)

    # Validate required dump file sections
    if timestep is None:
        raise ValueError("TIMESTEP section is missing")
    if num_atoms is None:
        raise ValueError("NUMBER OF ATOMS section is missing")
    if box_bounds is None:
        raise ValueError("BOX BOUNDS section is missing")
    if not columns:
        raise ValueError("ATOMS section is missing or empty.")

    for name in columns:
        if len(atom_data[name]) != num_atoms:
            raise ValueError(f"column '{name}': expected {num_atoms} value, "
                             f"but found {len(atom_data[name])}")

        atom_data[name] = np.array(atom_data[name])

    return atom_data, box_bounds, num_atoms, timestep
