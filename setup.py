"""Setup script for EthicalHack VM Manager."""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='ethicalhack-vm-manager',
    version='1.0.0',
    author='EthicalHack VM Manager Team',
    description='A comprehensive tool for managing ethical hacking lab VMs on VirtualBox',
    long_description=long_description,
    long_description_content_type='text/markdown',
    url='https://github.com/yourusername/ethical-hacking-vm-manager',
    packages=find_packages(),
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Intended Audience :: Information Technology',
        'Topic :: System :: Systems Administration',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
    ],
    python_requires='>=3.8',
    install_requires=[
        'click>=8.1.0',
        'psutil>=5.9.0',
    ],
    entry_points={
        'console_scripts': [
            'vmmanager=vmmanager.cli:cli',
        ],
    },
)
