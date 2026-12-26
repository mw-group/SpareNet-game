// What stands on top of any page and has to do with other players: whose card is open, whether the window for
// adding a friend or for the subscription is open, and the calls that ring. The game page writes here what it is
// doing, so that the server can be told with each pulse.

import { create } from 'zustand';

/** A friend is calling this member. */
export interface Ring { id: number; code: string; game: { id: string; title: string }; from: { id: string; name: string; avatar: string | null; plus?: boolean } }
/** A friend this member is calling, and what came of it. */
export interface Calling { id: string; name: string; state: 'ringing' | 'accepted' | 'declined' | 'ended' | 'missed' }

interface People {
  /** The player whose card is open. */
  player: string | null;
  /** The window for adding a friend is open. */
  adding: boolean;
  /** The subscription window is open. */
  plus: boolean;
  /** The congratulation after joining the subscription is showing. */
  party: boolean;
  /** The game whose page is open, and the code of the call this page is in. */
  playing: string;
  call: string;
  /** A game page that can begin a call is open. */
  canDial: boolean;
  /** The window for calling friends is asked for, with these friends ticked. */
  dial: string[] | null;
  rings: Ring[];
  calling: Calling[];
  /** A call this member accepted: the page of that game takes it up. */
  accepted: { game: string; code: string } | null;
}

export const usePeople = create<People>()(() => ({
  player: null, adding: false, plus: false, party: false, playing: '', call: '', canDial: false, dial: null, rings: [], calling: [], accepted: null,
}));

export const openPlayer = (id: string) => usePeople.setState({ player: id });
export const openAddFriend = () => usePeople.setState({ adding: true });
export const openPlus = () => usePeople.setState({ plus: true });
export const openDial = (ticked: string[] = []) => usePeople.setState({ dial: ticked });
