import csv
import ida_kernwin
import ida_name
import ida_segment

def main():
    path = ida_kernwin.ask_file(False, '*.csv', 'Import function names')
    if not path:
        return

    image_base = ida_segment.get_segm_by_name('.text').start_ea
    renamed = 0
    failed = 0
    with open(path, newline='', encoding='utf-8') as file:
        for row in csv.DictReader(file):
            name = row['name']
            if not name:
                continue
            address = image_base + int(row['address'], 16)
            if ida_name.get_name(address) == name:
                continue
            if ida_name.set_name(address, name, ida_name.SN_CHECK | ida_name.SN_NOWARN):
                renamed += 1
            else:
                print(f'Failed to name {address - image_base:08x}: {name}')
                failed += 1
    print(f'Imported {renamed} names and {failed} failed')

if __name__ == '__main__':
    main()
