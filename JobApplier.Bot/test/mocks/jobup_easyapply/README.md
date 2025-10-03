This mini project encapsulates a mock of the JobUp EasyApply web page form that we can use as a playground on which to test our bot.
The `example_form.mhtml` provides an example of what this page is supposed to look like. We try to emulate form control and validation behaviour along with file upload and finally submission.

The small mock we're going to build will run a local server to which the bot can connect through it's browser and navigate through the webpage.
The mock will also provide an endpoint to retrive the complete form fill values for validation. 
