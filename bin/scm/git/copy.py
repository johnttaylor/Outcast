""
import os, sys
import utils
from docopt.docopt import docopt
import scm.copy 
import scm.git.mount

#---------------------------------------------------------------------------------------------------------
def display_summary():
    scm.copy.display_summary()

#------------------------------------------------------------------------------
def run( common_args, cmd_argv ):
    args = docopt(scm.copy.USAGE, argv=cmd_argv)

    # The '--force' option does an recursive clone
    clone_args = ''
    if ( args['--force'] ):
        clone_args = '--recurse-submodules'

    # -b option is not supported/needed
    if ( args['-b'] != None ):
        sys.exit( "The '-b' option is not supported/needed.  Use a 'remote-ref' as the <id> argument" )

    # Default Package name
    pkg = args['<repo>']
    if ( args['-p'] ):
        pkg = args['-p']

    # Make sure the destination directory exists
    dst = os.path.join( os.getcwd(), args['<dst>'] )
    utils.print_verbose( f"Destination for the copy: {dst}" )
    utils.mkdirs( dst )

    # Validate the destination and the remote reference
    if ( args['--validate'] ):
        remote = f'{args["<origin>"]}/{args["<repo>"]}.git'
        refs   = {f'refs/heads/{args["<id>"]}', f'refs/tags/{args["<id>"]}'}
        cmd    = f'git ls-remote --exit-code --refs -- {remote} {" ".join(sorted(refs))}'
        result = utils.run_shell(cmd, False)
        if ( result[0] not in (0, 2) ):
            utils.check_results( result, f"ERROR: Failed to check repository: {args['<repo>']}" )
        if ( result[0] == 2 or not any(line.partition('\t')[2].strip() in refs for line in result[1].splitlines()) ):
            sys.exit( f"ERROR: Branch or tag not found: {args['<id>']}" )
        return


    # Create a clone of the repo
    # NOTE: I hate cloning the entire repo - but I have not found a way to get JUST a snapshot by a remote-ref
    cmd = f'git clone {clone_args} --branch {args["<id>"]} --depth=1 {args["<origin>"]}/{args["<repo>"]}.git {pkg}'
    utils.push_dir( dst )
    t = utils.run_shell( cmd, common_args['-v'] )
    if ( utils.is_error(t) ):   # Clean-up attempted cloned dir if there was failure
        utils.remove_tree( {args["<repo>"]} ) 
    utils.pop_dir()    
    utils.check_results( t, f"ERROR: Failed the retreive/clone the specified package/repository. Note: the <id> ({args['<id>']}) MUST be a git TAG." )

    # Remove the .git directory since this is a non-tracked copy
    gitdir = os.path.join( dst, pkg, ".git" )
    utils.remove_tree( gitdir, warn_msg="Not able to remove the .git directory for local copy" )