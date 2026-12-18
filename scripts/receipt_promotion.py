"""Draft receipt promotion transport. No token creation or live activation.

The caller must independently establish branch restrictions, trusted anchors,
credential custody, approved cutover and rollback before live use.
"""
import base64
import os
import subprocess
from pathlib import Path
from cap_receipt_pilot import git,require,Hold,SHA
from receipt_state_store import verified_lane

WRITERS=('cap','critical','federal','evidence','sentinel')
LIVE_URL='https://github.com/Lesterhau/humanity-loop.git'

def _command(repo,remote,args,token=None):
    # Explicit URL, no credential helper, no inherited Git config or tracing.
    env={'PATH':'/usr/bin:/bin','LANG':'C','GIT_CONFIG_NOSYSTEM':'1',
         'GIT_CONFIG_GLOBAL':'/dev/null','GIT_TERMINAL_PROMPT':'0',
         'GIT_NO_REPLACE_OBJECTS':'1'}
    if token is not None:
        require(remote==LIVE_URL,'credential_destination_mismatch')
        require(isinstance(token,str) and 20<=len(token)<=4096 and
                token.isascii() and not any(c.isspace() for c in token),'token_shape')
        auth=base64.b64encode(('x-access-token:'+token).encode()).decode()
        env.update(GIT_CONFIG_COUNT='1',GIT_CONFIG_KEY_0='http.'+LIVE_URL+'.extraheader',
                   GIT_CONFIG_VALUE_0='AUTHORIZATION: basic '+auth)
    try:
        return subprocess.run(['git','-C',str(repo),'-c','credential.helper=',
             '-c','core.hooksPath=/dev/null','-c','http.followRedirects=false',
             *args],env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
             stderr=subprocess.PIPE,check=True,timeout=90).stdout
    except (subprocess.SubprocessError,OSError):
        # Never expose transport stderr or credentials to workflow logs.
        raise Hold('receipt_transport_failed_inspect_remote_before_retry') from None

def _head(repo,remote,ref,token):
    raw=_command(repo,remote,['ls-remote','--exit-code','--refs',remote,ref],token)
    fields=raw.decode('ascii').split()
    require(len(fields)==2 and fields[1]==ref and SHA.fullmatch(fields[0]),'remote_ref_unverified')
    return fields[0]

def _promote(repo,writer,anchor,prior,candidate,remote,token=None):
    require(writer in WRITERS,'unknown_writer')
    require(all(isinstance(x,str) and SHA.fullmatch(x) for x in (anchor,prior,candidate)),
            'immutable_commit_required')
    ref='refs/heads/receipts/'+writer
    require(git(repo,'rev-parse','--is-bare-repository')==b'true\n','isolated_bare_repo_required')
    verified_lane(repo,writer,anchor,prior)
    verified_lane(repo,writer,anchor,candidate)
    if candidate!=prior:
        require(git(repo,'show','-s','--format=%P',candidate).decode().split()==[prior],
                'candidate_not_direct_fast_forward')
    require(_head(repo,remote,ref,token)==prior,'remote_stale_prior')
    if candidate!=prior:
        # Explicit CAS lease plus verified single parent. Never permits a
        # non-fast-forward relative to the exact expected remote tip.
        _command(repo,remote,['push','--porcelain','--no-follow-tags',
                 '--force-with-lease='+ref+':'+prior,remote,candidate+':'+ref],token)
    require(_head(repo,remote,ref,token)==candidate,'remote_readback_mismatch')
    return {'writer':writer,'ref':ref,'prior':prior,'head':candidate,
            'changed':candidate!=prior,'remote_readback':True}

def promote_disposable(repo,writer,anchor,prior,candidate,remote):
    """Offline test transport; local bare repository only, no credentials."""
    remote=Path(remote).resolve(strict=True)
    require(remote.is_dir() and remote!=Path(repo).resolve(),'separate_disposable_remote_required')
    require(git(remote,'rev-parse','--is-bare-repository')==b'true\n','disposable_bare_remote_required')
    return _promote(repo,writer,anchor,prior,candidate,str(remote))

def promote_live(repo,writer,anchor,prior,candidate,token):
    """Draft authenticated transport; intentionally not wired to any workflow.

    A caller must supply an independently verified lane-specific App token.
    This function cannot establish the identity or scope of a supplied token.
    """
    require(os.environ.get('HL_RECEIPT_PROMOTION_AUTHORIZED')=='yes',
            'live_promotion_not_authorized')
    require(bool(token),'lane_token_required')
    return _promote(repo,writer,anchor,prior,candidate,LIVE_URL,token)
